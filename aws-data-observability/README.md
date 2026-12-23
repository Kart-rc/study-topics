# Staff Engineer Track: AWS, Data Observability & Production Delivery

A daily ~20-minute Staff Engineer curriculum focused on building, observing, securing, and shipping production data platforms on AWS.

This track lives in `aws-data-observability/` and is completely independent of the `Day1`–`Day89` Distinguished Engineer bundles and `study-state.json` at the repository root.

## Core Pillars (Rotating Daily)

1. **Data Observability & Lineage** — Freshness SLIs, volume/completeness anomalies, schema drift, distribution shifts (PSI/KS), OpenLineage/Marquez, column-level lineage, alert fatigue suppression, and blast-radius graphs.
2. **AWS Data Platform Internals** — S3 throughput & prefix partitioning, Apache Iceberg metadata/compaction/branching, AWS Glue Data Catalog & Data Quality (DQDL), EMR on EKS / Spark AQE & shuffle tuning, MSK (Kafka) partition skew & consumer lag, Kinesis, Lake Formation, Athena, and Redshift.
3. **Staff Engineer Judgment** — Data contracts, SLOs & error budgets, Write-Audit-Publish (WAP) circuit breakers, RFC trade-off matrices, systemic incident postmortems, multi-region DR, and FinOps cost observability.
4. **Tooling & Instrumentation** — OpenTelemetry trace propagation across batch & streaming pipelines, CloudWatch Embedded Metric Format (EMF), Amazon Managed Prometheus (AMP) & Grafana, dbt tests, Soda, Great Expectations, and PyDeequ.
5. **CI/CD, Containers & Progressive Delivery** — GitHub Actions OIDC to AWS IAM, reusable workflows, data-contract CI gates, ECS vs. EKS scheduling & Karpenter, Blue-Green & Canary rollouts (ALB weighted targets, CodeDeploy, Argo Rollouts) with automated metric rollback, and supply-chain security.

## 20-Minute Daily Lesson Structure

| Block | Minutes | Purpose |
| --- | --- | --- |
| 1. Production Incident & Hook | 2 min | A concrete AWS / data failure that shows why the concept matters. |
| 2. Mechanism & Architecture | 6 min | Plain-language explanation, SVG architecture diagram, and real code/config. |
| 3. Interactive Lab & Walkthrough | 5 min | Toggle failure modes and parameters; inspect runnable stdlib Python code. |
| 4. Staff Tradeoffs & RFC Lens | 4 min | Cost, latency, org adoption, failure boundaries, and when *not* to use it. |
| 5. Staff Readiness Check | 3 min | 3 scenario questions (prediction, rationale, boundary) + 1 RFC/postmortem prompt. |

## How to Read Locally

1. Clone this repository (or download ZIP from GitHub).
2. Open `aws-data-observability/index.html` in any browser.
3. Choose a day and click into `DayN/lesson.html` (offline, standalone, zero external JS/CSS) or read `DayN/lesson.md`.
4. Run the accompanying Python verification script: `python3 aws-data-observability/DayN/example.py`.

## Schedule & Spaced Review

- **Schedule**: Daily at **6:00 PM America/Los_Angeles (9:00 PM America/New_York)** via Antigravity scheduled automation.
- **Spaced Review**: Due topics resurface at **1, 3, 7, 14, and 30 calendar days** as concise 1–2 minute recall checks inside future lessons.
- **Manifest**: `aws-data-observability/state.json` tracks all generated days, covered topics, pillar rotation, and review keys.
