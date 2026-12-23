# Day 1: Write-Audit-Publish (WAP) Circuit Breakers on AWS S3 + Apache Iceberg

**Date:** 2026-12-23  
**Pillars:** Data Observability (`data-observability`) · AWS Lakehouse Internals (`aws-data-platform`) · CI/CD Mental Model (`cicd-containers`)  
**Estimated Time:** 20 minutes  

---

## 1. The 2-Minute Incident Hook: "Everything Was Green, Yet Revenue Was 100× Wrong"

At 9:05 AM, your VP of Finance opens the executive dashboard powered by Amazon Athena and Redshift. Daily revenue shows **$48.9 million** instead of **$489,000**.

You check your operational monitors:
- **Airflow / Step Functions:** Green (`EXIT 0`)
- **EMR on EKS Spark job:** Green (10,120 rows written in 42 seconds)
- **CloudWatch Errors:** `0`

What happened? An upstream checkout microservice deployed a refactor that began emitting `amount` in **cents** instead of **dollars**. Every single row was valid JSON, valid `DOUBLE`, and non-null—so Spark happily appended the batch straight into `prod.orders` on S3. By the time a human noticed 3 hours later, **three downstream consumers** (Athena Exec Revenue, Redshift Finance Mart, and SageMaker Fraud Features) had ingested the corrupted data.

**Why traditional observability failed:** Passive monitoring detects bad data *after* it lands in production. As a Staff Engineer, you want **Blue-Green deployment semantics for data**—where bad batches are caught *before* consumers ever see them.

---

## 2. Mechanism & AWS Architecture (6 minutes)

### The Pattern: Write-Audit-Publish (WAP)

Think of **WAP** as **Blue-Green / Canary deployment for your data lake**:
1. **Write (Stage):** Write the incoming batch to an isolated **Apache Iceberg branch** (e.g., `audit_2026_12_23_09`) stored in the same S3 bucket and Glue Data Catalog. Production queries reading `main` still point to `snap_100` and see zero uncommitted files.
2. **Audit (Gate):** Run automated data-observability checks (volume, freshness, null rate, uniqueness, distribution) directly against `prod.orders.branch_audit_2026_12_23_09` using **AWS Glue Data Quality (DQDL)**, **PyDeequ**, or Spark SQL assertions.
3. **Publish (Atomic Pointer Swap):**
   - **If all gates pass:** Fast-forward `main` to `snap_101` (`ALTER TABLE ... FAST FORWARD`). This is an **atomic metadata-only swap** in the AWS Glue Data Catalog (milliseconds, zero data copied).
   - **If any gate fails:** **Do NOT advance `main`.** Leave the bad snapshot on the audit branch for forensic debugging, emit a structured CloudWatch EMF metric + PagerDuty/Slack alert with exact failing rules, and keep downstream consumers clean on `snap_100`.

### AWS Architecture Flow

```
Upstream MSK / S3 Raw
        │
        ▼
  EMR on EKS / Glue Spark
  (spark.wap.branch = audit_2026_12_23_09)
        │  1. WRITE isolated Parquet + manifest (snap_101)
        ▼
  Iceberg Table (S3 + Glue Data Catalog)
   ├─ main ────────────────► snap_100 (Live: Athena, Redshift, ML)
   └─ branch_audit_... ────► snap_101 (Isolated staging snapshot)
                                │
                                ▼  2. AUDIT (Glue Data Quality / PyDeequ)
                     ┌──────────┴──────────┐
                     │ PASS                │ FAIL (Circuit Open)
                     ▼                     ▼
          3a. FAST FORWARD main     3b. HOLD main at snap_100
          main ──► snap_101         Keep branch for forensics
          (Atomic, 0 bytes copied)  Emit EMF metric + Page Owner
```

### Real Spark + Iceberg + Glue SQL Implementation

Enable WAP once on your Iceberg table in AWS Glue Data Catalog:

```sql
ALTER TABLE glue_catalog.prod.orders
SET TBLPROPERTIES (
  'write.wap.enabled' = 'true'
);
```

Run the Spark job on EMR on EKS or AWS Glue using an isolated branch per run:

```python
from pyspark.sql import SparkSession

run_branch = "audit_2026_12_23_09"

spark = (
    SparkSession.builder
    .config("spark.sql.catalog.glue_catalog", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.glue_catalog.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
    .config("spark.sql.catalog.glue_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
    .config("spark.wap.branch", run_branch)
    .getOrCreate()
)

# 1. WRITE: Create branch from current main and append new batch
spark.sql(f"ALTER TABLE glue_catalog.prod.orders CREATE OR REPLACE BRANCH {run_branch}")
incoming_df.writeTo("glue_catalog.prod.orders").append()

# 2. AUDIT: Query ONLY the staged branch (main is untouched!)
audit_df = spark.sql(f"""
  SELECT
    COUNT(*) AS row_count,
    AVG(amount_usd) AS avg_order_usd,
    AVG(CASE WHEN customer_id IS NULL THEN 1.0 ELSE 0.0 END) * 100 AS null_customer_pct,
    (1.0 - COUNT(DISTINCT order_id) * 1.0 / NULLIF(COUNT(*), 0)) * 100 AS dup_pct
  FROM glue_catalog.prod.orders.branch_{run_branch}
  WHERE event_hour = TIMESTAMP '2026-12-23 09:00:00'
""").collect()[0]

# Compare against 7-day rolling baseline (or run AWS Glue Data Quality DQDL ruleset)
assert 7000 <= audit_df["row_count"] <= 14000, f"Volume anomaly: {audit_df['row_count']}"
assert audit_df["avg_order_usd"] <= 97.0, f"Distribution spike: {audit_df['avg_order_usd']}"
assert audit_df["null_customer_pct"] <= 1.0, f"Null spike: {audit_df['null_customer_pct']}%"
assert audit_df["dup_pct"] <= 0.1, f"Duplicate spike: {audit_df['dup_pct']}%"

# 3. PUBLISH: Atomic pointer swap (no S3 data copy!)
spark.sql(f"""
  CALL glue_catalog.system.fast_forward('prod.orders', 'main', '{run_branch}')
""")
spark.sql(f"ALTER TABLE glue_catalog.prod.orders DROP BRANCH {run_branch}")
```

**Why Iceberg branches beat the old `_staging` table copy pattern:**
- **Zero copy cost & latency:** Copying 500 GB of Parquet files from `orders_staging` to `orders_prod` costs S3 PUTs, EMR compute, and minutes of latency. Iceberg `fast_forward` updates a single metadata pointer in Glue Catalog.
- **Forensic preservation:** When an audit fails, the exact failing dataset remains queryable in Athena via `SELECT * FROM prod.orders FOR VERSION AS OF 'audit_2026_12_23_09'` so engineers can debug without re-running the pipeline.

---

## 3. Hands-On Walkthrough & Interactive Lab (5 minutes)

Run the accompanying Python model to see how **Direct Append**, **WAP Fail-Closed**, and **WAP Row-Level Quarantine** behave across 5 concrete production scenarios:

```bash
python3 aws-data-observability/Day1/example.py
```

Key scenario outcomes from `example.py`:

| Scenario | Direct Append | WAP Fail-Closed | WAP Row-Level Quarantine |
| --- | --- | --- | --- |
| `healthy` (10,240 rows, $49.10 avg) | Publishes `snap_101` | Publishes `snap_101` | Publishes `snap_101` |
| `unit_bug_100x` ($4,890 avg) | **Poisons 3 consumers** | Holds `snap_100` (0 poisoned, stale) | Escalates to fail-closed (holds `snap_100`) |
| `upstream_null_drop` (38% null `customer_id`) | **Poisons 3 consumers** | Holds `snap_100` (0 poisoned, stale) | Publishes 62% clean rows, quarantines 3,792 rows *(warning: understates total revenue!)* |
| `volume_cliff` (1,200 rows, -88%) | **Poisons 3 consumers** | Holds `snap_100` (0 poisoned, stale) | Escalates to fail-closed (row filters can't fix missing rows!) |
| `duplicate_replay` (+99% rows, 49% dups) | **Poisons 3 consumers** | Holds `snap_100` (0 poisoned, stale) | Quarantines duplicate rows |

Open `Day1/lesson.html` in a browser to explore all 5 scenarios interactively and step through the execution trace.

---

## 4. Staff Engineer Tradeoffs & RFC Judgment (4 minutes)

Senior engineers ask: *"How do I implement WAP?"*  
Staff engineers ask: *"Where does WAP hurt us, and how do we bound its failure modes?"*

1. **Correctness SLO vs. Freshness SLO (The Core Tradeoff):**
   - WAP fail-closed intentionally **trades freshness for correctness**.
   - **Rule of thumb:** Use **fail-closed WAP** on Tier-1 financial, billing, ML training, and executive tables where wrong numbers cause irreversible decisions. Use **warn-and-publish (non-blocking audit)** on exploratory logs where stale data is worse than minor noise.
2. **Row-Level Quarantine Trap:**
   - Splitting bad rows into `orders_quarantine` works great for *independent record defects* (e.g., malformed email on 0.5% of users).
   - It is **dangerous for aggregate metrics**: if 38% of orders have a null `customer_id` and you quarantine them, your published `orders` table looks "clean" on schema checks, **but total revenue is silently understated by 38%!** Always couple quarantine with a **quarantine-rate circuit breaker** (e.g., fail-closed if `quarantined_pct > 2%`).
3. **Concurrent Writers Conflict:**
   - `fast_forward('main', 'audit_branch')` fails if another job advanced `main` while your audit ran.
   - **Fix:** For multi-writer tables, serialize publishes per table (or partition lock via Step Functions / DynamoDB lock) or use `cherrypick_snapshot` for append-only batches—knowing that `cherrypick` creates a new snapshot and re-validates only commit conflicts, not cross-batch statistical invariants.
4. **AWS FinOps & Iceberg Maintenance Gotcha:**
   - Failed audit branches keep referencing S3 Parquet files forever unless cleaned up!
   - **Fix:** Set branch retention (`RETAIN 7 DAYS`) and schedule regular `expire_snapshots` + `remove_orphan_files` maintenance jobs so failed branches don't quietly bloat your S3 bill.
5. **CI/CD Parallel (GitHub Actions + ECS/EKS):**
   - Notice the architectural symmetry: in ECS/EKS Blue-Green deployments, you deploy the green task set, run synthetic health & error-rate checks against a test listener, and only shift ALB production traffic if checks pass. WAP brings the exact same **deploy → verify → atomic traffic shift** invariant to data engineering.

---

## 5. Staff Readiness Check (3 minutes)

Attempt all three questions before expanding the answer key.

### Question 1 (Prediction)
Your `prod.orders` table uses **WAP Fail-Closed** with a 30% volume-drop threshold. At 2:00 PM, an Amazon MSK broker issue slows ingestion so only 1,200 rows (12% of baseline) land in the hourly batch. What do Amazon Athena users querying `prod.orders` see at 2:05 PM?
- **A.** They see the 1,200 new rows with a warning banner.
- **B.** They still see the previous `snap_100` data; the 2:00 PM batch stays isolated on the audit branch and the Freshness SLO alert fires.
- **C.** Athena returns an HTTP 503 error until the audit branch is manually dropped.

### Question 2 (Rationale)
Why can **row-level quarantine** silently corrupt an executive revenue dashboard even when every published row passes all column-level quality checks?
- **A.** Because quarantining a large fraction of valid monetary transactions with a missing secondary attribute (like `customer_id`) leaves the published table syntactically valid while understating aggregate sums.
- **B.** Because Iceberg branches automatically merge quarantined rows back into `main` on compaction.
- **C.** Because AWS Glue Data Catalog rejects tables that have more than one branch.

### Question 3 (Boundary / FinOps)
Six months after adopting WAP across 200 Iceberg tables, your S3 storage bill grows 3× faster than raw data ingestion. What is the most likely WAP-specific root cause?
- **A.** `fast_forward` copies all Parquet files into a new S3 prefix on every publish.
- **B.** Failed audit branches were never given retention policies or expired, pinning old snapshots and preventing `expire_snapshots` / `remove_orphan_files` from reclaiming S3 objects.
- **C.** AWS Glue Data Quality charges per gigabyte stored in S3.

<details>
<summary>Reveal Answer Key & Rationales</summary>

1. **B.** `main` remains atomically pinned to `snap_100` until the audit passes. Consumers never get an error or partial batch; instead, you explicitly trade freshness (which triggers a freshness alert) to protect correctness. (A describes warn-only/direct append; C is false because Iceberg reads from `main` are unaffected by branches.)
2. **A.** Row-level quarantine enforces row invariants, not batch-level completeness invariants. If 38% of real revenue rows are diverted to a quarantine table due to a nullable foreign key bug, `SUM(amount_usd)` silently drops 38%. That is why Staff engineers add a max-quarantine-percentage circuit breaker. (B and C are false.)
3. **B.** Iceberg `fast_forward` is metadata-only (so A is false), and Glue Data Quality bills by DPU-hours rather than S3 storage (so C is false). Unexpired branches pin their referenced data files on S3 indefinitely.

</details>

### Staff RFC Mini-Prompt (Optional 2-Minute Reflection)
> You are proposing WAP for 80 tables owned by 6 product teams. Two teams push back: *"We can't afford to stall our real-time marketing table when 0.2% of records have a null UTM tag."*  
> **How do you tier your WAP policy across tables (Tier 0 / Tier 1 / Tier 2) so teams adopt it willingly without weakening financial correctness?**
