# Day 3: Data Contracts in Practice: Producer-Owned Schemas, Breaking-Change Budgets & CI/CD CDC Gates on AWS

**Date:** 2026-12-28  
**Pillars:** Staff Architecture Judgment (`staff-judgment`) · Data Observability (`data-observability`) · CI/CD & Delivery (`cicd-containers`)  
**Estimated Time:** 20 minutes  

---

## 0. Spaced Repetition Recall (2 minutes)
*Reviewing Day 2: Iceberg Manifest Compaction (`day2-manifest-compaction`) and Day 1: WAP Circuit Breakers (`day1-wap-circuit-breaker`)*

1. **Recall 1 (Day 2):** Why does running hourly `CALL system.rewrite_data_files()` fail to fix Athena query planning timeouts and S3 503 SlowDown errors on streaming tables?
   - *Answer:* `rewrite_data_files` bin-packs Parquet data files, but leaves thousands of small manifest files uncoalesced in the manifest list. Query planning scales with manifest file count, not data size. Staff engineers must schedule `CALL system.rewrite_manifests()` to coalesce manifests and eliminate metadata S3 GET bottlenecks.
2. **Recall 2 (Day 1):** Why does naive row-level quarantine create silent data corruption in downstream financial reporting even if every published row passes schema validation?
   - *Answer:* Stripping invalid rows without an aggregate threshold allows partial data to publish cleanly (`quarantined_pct = 8%`), silently dropping total revenue (`SUM(amount)` drops by 8%). Staff engineers must bound quarantine rates with a hard threshold (e.g. `<= 2%`) and fail-closed if breached.

---

## 1. The 2-Minute Incident Hook: "The 4:30 PM Friday Backend PR That Blew Up Monday Financials"

At 4:30 PM on Friday, a backend engineer in the `checkout-service` team merges a routine refactor:
```diff
- order_total: 129.50          # numeric float/decimal
+ order_total: "$129.50"        # formatted string with currency symbol
```
Unit tests in the microservice pass. The service deploys to AWS ECS via GitHub Actions. Orders continue processing smoothly in PostgreSQL.

At 7:00 AM on Monday, the Chief Financial Officer opens the executive ARR dashboard for the board meeting:
```
FATAL: dbt execution failed in model 'fct_monthly_financial_reconciliation'.
NumberFormatException: For input string: "$129.50"
Pipeline aborted at 02:14 UTC. Downstream tables stale by 29 hours.
```

The data engineering on-call gets paged. They spend 5 hours:
1. Tracing Kafka messages to figure out which microservice changed the format.
2. Hunting down the backend PR on GitHub.
3. Writing a hotfix Spark UDF to strip dollar signs.
4. Backfilling 48 hours of S3 Iceberg partitions.

**The Postmortem Failure:** The postmortem document proposes: *"Add more data tests in dbt and page the data team earlier."*  
**The Staff Engineer Intervention:** *"Adding more downstream alerts solves nothing. We are turning data engineers into full-time janitors for backend microservice changes. We must shift schema ownership left to the producers using Data Contracts enforced in CI, backstopped by runtime ingestion circuit breakers that page the producer, not us."*

---

## 2. Mechanism & AWS Architecture (6 minutes)

### The Core Problem: The Producer-Consumer Disconnect

```
┌────────────────────────────────┐         ┌────────────────────────────────┐
│   Producer: checkout-service   │         │    Consumer: Data Platform     │
│  - Owns ECS service & DB       │         │  - Owns Lakehouse & Warehouses │
│  - Optimized for shipping code │         │  - Accountable for BI & ML     │
│  - No visibility into dbt/BI   │         │  - Zero control over upstream  │
└────────────────┬───────────────┘         └────────────────┬───────────────┘
                 │                                          ▲
                 ▼                                          │
            Event Stream ──────── (Breaking Schema) ────────┘
```

Traditional organizations either tolerate constant breakage or form bureaucratic "data governance review committees" that slow down engineering velocity. Staff engineers solve this structurally with **Data Contracts as Code**.

---

### The Anatomy of a Production Data Contract

A Data Contract is a versioned, machine-readable declaration (`contract.yaml`) committed to the producer's repository or a centralized contract registry:

```yaml
version: "1.2.0"
contract_id: "contract_order_events"
producer_service: "checkout-service"
owner_team: "#team-checkout-oncall"
dataset: "orders_stream"
sla:
  freshness_seconds: 300
  max_quarantine_pct: 2.0
compatibility_mode: "BACKWARD"

schema:
  order_id:
    type: "string"
    nullable: false
    description: "UUID v4 order identifier"
  customer_id:
    type: "string"
    nullable: false
  order_total:
    type: "float"
    nullable: false
    description: "Total order value in USD"
  billing_country:
    type: "string"
    nullable: false
  legacy_promo_code:
    type: "string"
    nullable: true
    deprecated: true
    deprecation_date: "2026-11-15"
    removal_deadline: "2026-12-15"  # 30-day grace period expired!

downstream_consumers:
  - service: "finance_reconciliation"
    tier: "tier_1_critical"
    contact: "#team-finance-eng"
  - service: "tax_dbt_model"
    tier: "tier_1_critical"
  - service: "fraud_inference_v2"
    tier: "tier_1_critical"
  - service: "executive_arr_dashboard"
    tier: "tier_1_critical"
```

---

### Layer 1: Shifting Left — The GitHub Actions Pre-Merge CI Gate

Before any producer code or schema migration merges to `main`, GitHub Actions evaluates the contract diff:

```
[Producer PR in checkout-service]
               │
               ▼
   [GitHub Actions CI Job]
   1. Checkout PR schema vs. AWS Glue Schema Registry / Git Contract
   2. Run Contract Linter (`contract-cli check --target-branch main`)
               │
      ┌────────┴────────┐
      ▼                 ▼
[Compatible]       [Breaking Change Detected!]
  Merge PASS         1. Query OpenLineage for downstream consumers
                     2. Compute Blast Radius: 4 critical models broken
                     3. Block PR: Exit Code 1
                     4. Post automated PR comment with migration guidance
```

#### The Breaking-Change Budget & Tombstoning Protocol
How do producers make necessary changes without permanent gridlock?
- **Additive Changes (Non-breaking):** Adding optional/nullable fields (`nullable=true`) or fields with defaults is auto-approved by CI.
- **Subtractive Changes (Breaking):** A field **cannot be dropped** in CI until it has been tombstoned (`deprecated: true`) for at least the SLA grace window (typically 30 days).
- **The Tombstoning Workflow:**
  1. **Day 0:** Producer marks field `@deprecated(removal_deadline = "Day 30")` in contract.
  2. **Day 1–25:** Automated CI bots open migration tickets for downstream consumer teams.
  3. **Day 30+:** CI checks consumer query logs (via Athena query history / CloudTrail). Once consumer queries drop to zero, the producer drops the field cleanly.

---

### Layer 2: Runtime Defense — The CDC Ingestion Circuit Breaker

What if an emergency hotfix or direct database migration bypasses the application PR CI?  
The AWS ingestion gateway provides runtime structural defense:

```
                  Amazon MSK / Kinesis (Order Events)
                                │
                                ▼
         Ingestion Gateway (AWS Lambda / EMR Spark Streaming)
                                │
            ┌───────────────────┴───────────────────┐
            ▼                                       ▼
     Valid Records (92%)                   Invalid Records (8%)
            │                                       │
            ▼                                       ▼
   Iceberg WAP Staging Branch             s3://prod-dlq/orders/
   (wap_branch_batch_101)                 - Embedded violation diff
            │                             - Producer commit metadata
            │                             - Schema registry hash
            ▼                                       │
    Glue Data Quality Gate                          ▼
    - Quarantine Rate = 8.0%               Amazon EventBridge
    - Max Allowed = 2.0%                            │
            │                                       ▼
    ┌───────┴───────┐                      AWS SNS / PagerDuty
    ▼               ▼                     (Alert routed to PRODUCER,
[PASS]           [TRIP BREAKER]            not Data Platform!)
Commit to Main   - Drop WAP branch
                 - Zero partial rows publish
                 - Trigger P1 Producer Alert
```

---

## 3. Hands-On Walkthrough & Simulation Results (5 minutes)

Execute the Python simulation model:
```bash
python3 aws-data-observability/Day3/example.py
```

### Simulation Matrix 1: Pre-Merge CI Contract Linter

| Proposed Change Scenario | Change Type | Violations | CI Decision | Broken Downstream Consumers |
| --- | --- | --- | --- | --- |
| `add_optional_field` | `ADD_FIELD` | 0 | **PASS** | 0 (Safe) |
| `add_required_field_no_default` | `ADD_FIELD` | 1 | **REJECT** | 3 (`finance_recon`, `tax_dbt`, `fraud_v2`) |
| `drop_field_unannounced` | `DROP_FIELD` | 1 | **REJECT** | 2 (`finance_recon`, `tax_dbt`) |
| `drop_field_tombstoned_expired` | `DROP_FIELD` | 0 | **PASS** | 0 (Grace window honored; consumers migrated) |
| `type_mutation_float_to_string`| `MUTATE_TYPE`| 1 | **REJECT** | 4 (`finance_recon`, `tax_dbt`, `fraud_v2`, `arr_dash`) |
| `rename_field_without_alias` | `RENAME_FIELD`| 1 | **REJECT** | 3 (`finance_recon`, `fraud_v2`, `arr_dash`) |

---

### Simulation Matrix 2: Runtime Stream Ingestion (10,000 Events with 8.0% Corrupted Payloads)

| Runtime Mode | Published Records | Quarantined Records | Lakehouse Corrupted? | Circuit Breaker Tripped? | Alert Recipient | Est. MTTR |
| --- | --- | --- | --- | --- | --- | --- |
| `naive_pass_through` | 10,000 | 0 (0.0%) | **YES** | False | **Data Platform Team (Misattributed!)** | **240 min** |
| `silent_quarantine` | 9,200 | 800 (8.0%) | False | False | **None (Silent Undercount of $100K!)** | **720 min** |
| `staff_circuit_breaker`| **0** | **800 (8.0%)** | **False** | **YES (Tripped)** | **Producer Service On-Call (`#checkout`)**| **15 min** |

### Key Architectural Takeaways:
1. **Pre-merge prevention eliminates 95% of incidents:** Catching breaking changes in GitHub Actions costs 30 seconds of CI compute vs. 4 hours of data lake backfilling.
2. **The "Silent Quarantine" Trap:** Quarantining 800 records without tripping a circuit breaker lets downstream jobs run, but silently undercounts financial revenue by $100,000.
3. **Fail-Closed Protection:** The `staff_circuit_breaker` abandons the Iceberg WAP branch when the quarantine rate breaches 2.0%, preventing partial data poisoning while alerting the responsible team with a 15-minute rollback path.

---

## 4. Staff Engineer Tradeoffs & RFC Judgment (4 minutes)

When introducing Data Contracts, junior and senior engineers focus on syntax (YAML vs. Protobuf vs. JSON Schema).  
Staff engineers focus on **incentives, organizational boundaries, and operational ergonomics**:

### 1. The Gatekeeping Anti-Pattern vs. Automated Guardrails
- **The Anti-Pattern:** Creating a centralized Data Governance Council that manually approves PRs. Developers quickly route around it using untyped JSON blobs or generic string columns.
- **The Staff Design:** Fully automated CI gates with clear error messages. If a PR fails, the error message must explain:
  1. Exactly which contract rule was violated.
  2. Which downstream services and pipelines are at risk.
  3. The exact code snippet to resolve it (e.g., how to add a tombstone annotation or default value).

### 2. Who Owns the Dead-Letter Queue (DLQ)?
- If the Data Platform team owns the DLQ, data engineers spend their weeks debugging payload schemas.
- **The Staff Rule:** The producer owns the DLQ. Ingestion gateways tag DLQ S3 objects with the producer's AWS IAM identity and contract version. CloudWatch alarms page the producer's on-call rotation when DLQ entry rates exceed normal variance.

### 3. Reversibility & The "Dual-Write / Expand-Contract" Migration Pattern
- When a producer must rename a field (e.g. `customer_id` -> `account_uuid`):
  - **Phase 1 (Expand):** Producer writes both `customer_id` and `account_uuid`. Contract marks `customer_id` deprecated.
  - **Phase 2 (Migrate):** Downstream consumers switch queries to `account_uuid`.
  - **Phase 3 (Contract):** Once telemetry verifies zero reads on `customer_id` for 30 days, the producer safely drops `customer_id`.

---

## 5. Staff Readiness Check (3 minutes)

Attempt all three scenario questions before revealing the answer key.

### Question 1 (Organizational Governance & Shift Left)
A checkout engineering team wants to rename `user_id` to `account_uuid` in their order event stream. In the past, similar changes broke downstream analytics and paged the data platform team at 3 AM. How should a Staff Engineer prevent this without introducing manual PR approval bottlenecks?
- **A.** Require all backend PRs to be approved by a data platform tech lead in Jira before merge.
- **B.** Implement producer-owned data contracts in Git / AWS Glue Schema Registry; run an automated contract linter in the producer's GitHub Actions CI pipeline that fails the PR if breaking changes are introduced without an active deprecation grace period.
- **C.** Catch the change using Great Expectations in the lakehouse Bronze table after ingestion and silently discard non-matching events.

### Question 2 (Deprecation Lifecycle & Breaking Change Budgets)
A product team needs to deprecate `billing_zip_code` to comply with a new global privacy regulation. Downstream, 14 dbt models and 3 executive dashboards query this column. What is the Staff-level deprecation protocol?
- **A.** Delete the field immediately in the upstream database migration and let consumers fix their queries when they break.
- **B.** Tombstone the field in the data contract with `@deprecated(removal_date="YYYY-MM-DD")`, announce the deprecation window (e.g. 30 days) to registered downstream owners identified in the contract, monitor downstream query access via S3/CloudTrail/Athena access logs, and only drop the field in CI once the deadline passes and consumer usage hits zero.
- **C.** Duplicate the entire Kafka topic into `orders_v2` and maintain both topics indefinitely with parallel ingestion jobs.

### Question 3 (Runtime Ingestion & Blast-Radius Circuit Breakers)
An upstream microservice accidentally runs a rogue script in production that changes `unit_price` from numeric cents (`1999`) to formatted currency strings (`"$19.99"`), bypassing PR CI. The ingestion pipeline into Apache Iceberg processes 20,000 events/minute. How should the ingestion circuit breaker react?
- **A.** Ingest all records into the Bronze table anyway; let downstream analytical models handle string-to-float casting with `TRY_CAST`.
- **B.** Silently drop the invalid string records into a Dead-Letter Queue (DLQ) so the primary pipeline continues running without interruption.
- **C.** Route corrupted records to a Dead-Letter S3 prefix with producer error metadata, calculate the batch quarantine rate, and because the rate (100% of rows) exceeds the `max_quarantine_pct` threshold (2%), trip the circuit breaker (fail-closed via WAP branch drop) and page the *producer service* on-call engineer with the contract violation diff.

<details>
<summary>Reveal Answer Key & Rationales</summary>

1. **B.** Shift left: Contracts as code evaluated in producer CI pipelines catch breaking changes before merge. (A creates bureaucratic gridlock; C allows bad data to reach runtime, turning data engineers into triage janitors.)
2. **B.** Safe schema evolution requires a structured deprecation lifecycle: tombstoning, automated consumer notifications, access log verification, and verified zero usage before removal. (A breaks production; C creates technical debt and doubles infrastructure costs.)
3. **C.** Fail closed: When a breaking schema change corrupts a stream, silent quarantine leads to massive revenue undercounting, while pass-through corrupts the lakehouse. Tripping the circuit breaker preserves data integrity and routes the page to the team that introduced the defect. (A poisons storage; B causes silent data loss.)

</details>

---

## 6. Staff RFC Mini-Prompt (Optional Reflection)

> **Context:** Your organization operates 80 microservices writing to Amazon MSK and 450 downstream analytical pipelines on AWS S3 / Iceberg / Athena. You are tasked with drafting the enterprise-wide Data Contract standard.  
> **Challenge:** Draft a 3-bullet Staff Architectural RFC addressing:
> 1. **Contract Specification & Storage:** Where does the contract live, how is it versioned (SemVer), and how do producer CI pipelines validate it against AWS Glue Schema Registry?
> 2. **Breaking-Change Budget & Deprecation Lifecycle:** How do you balance producer delivery speed against consumer stability (tombstoning, SLA grace windows, and automated downstream owner notifications)?
> 3. **Runtime Defense & Attribution:** When an uncontracted breaking change arrives at runtime (e.g. direct DB alter), how does the ingestion tier fail safely and route pages to producers rather than data engineers?
