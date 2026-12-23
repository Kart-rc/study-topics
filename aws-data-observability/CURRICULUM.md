# Staff Engineer Curriculum & Daily Execution Contract

## Program Goal
Develop Staff-level engineering depth in **AWS data platforms**, **data observability**, **instrumentation**, and **production CI/CD & container delivery (GitHub Actions, ECS, EKS, Blue-Green, Canary)** through one focused ~20-minute lesson every day.

## Isolation Guarantee
- All files for this track MUST live strictly under `aws-data-observability/`.
- NEVER modify root `Day1`–`DayN` directories, root `study-state.json`, root `index.html`, or root `DAILY_TASK.md`.
- Always verify `npm run test:models` at repo root still passes before pushing so the existing `browser-smoke.yml` workflow stays green.

## Five-Pillar Rotation & Topic Bank

Rotate pillars so consecutive days feel fresh and cross-pollinate concepts across the stack:

### Pillar 1: Data Observability & Lineage (`data-observability`)
- Write-Audit-Publish (WAP) circuit breakers with Apache Iceberg branches & Glue Data Quality *(Day 1)*
- Freshness SLIs vs. Pipeline Success: Watermarks, event-time vs. processing-time lag, and multi-window burn-rate alerts
- Volume & Completeness Anomaly Detection: Seasonal baselines (EWMA / Holt-Winters / STL) vs. static thresholds to kill alert fatigue
- Schema Drift & Compatibility Contracts: Avro/Protobuf/JSON Schema evolution in Glue Schema Registry and CI PR gates
- Distribution Shift at Scale: PSI, KS test, and sketch-based (HyperLogLog / t-digest / KLL) column profiling on billions of rows
- OpenLineage & Column-Level Lineage: Capturing Spark/Airflow/dbt/Athena lineage events and building automated blast-radius impact maps
- Alert Routing, Ownership & Triage: Mapping table-level anomalies to owning microservices and Git commits to slash MTTR
- Quarantine Tables & Dead-Letter Data Patterns: Isolating bad records without stalling clean partitions

### Pillar 2: AWS Data Platform Internals (`aws-data-platform`)
- Apache Iceberg Metadata Internals on S3: Manifest lists, small-file compaction, snapshot expiration, and Athena/Spark read amplification
- S3 Request-Rate & Prefix Partitioning: Avoiding 503 SlowDown on petabyte-scale Spark/EMR jobs and KMS request throttling
- AWS Glue Data Catalog & Lake Formation: Fine-grained column/row security, cross-account RAM sharing, and governance overhead
- EMR on EKS vs. EMR on EC2 vs. Glue Spark: Shuffle service architecture, Spot interruption handling, and Spark AQE skew joins
- Amazon MSK (Kafka) Observability: Consumer group lag, partition skew, under-replicated partitions, rebalance storms, and Tiered Storage
- Amazon Kinesis Data Streams: Enhanced Fan-Out (EFO), shard splitting, iterator age spikes, and backpressure design
- Amazon Athena & Redshift Internals: Partition projection, data skipping via Parquet/Iceberg min-max stats, Redshift RA3 & WLM concurrency

### Pillar 3: Staff Engineer Judgment & Architecture (`staff-judgment`)
- Data Contracts in Practice: Shifting quality left from data consumers to microservice producers without creating organizational gridlock
- Designing Data SLOs & Error Budgets: Negotiating freshness vs. completeness vs. cost with Product and Finance stakeholders
- FinOps & Cost Observability on AWS: Query attribution tags, S3 Intelligent-Tiering vs. lifecycle rules, NAT Gateway traps, and Spark cost-per-TB metrics
- Writing High-Leverage Staff RFCs: Framing blast radius, reversibility, two-way doors, and explicit non-goals
- Blameless Postmortems & Systemic Fixes: Moving from "add another alert" to structural invariants and self-healing pipelines
- Multi-Region & Disaster Recovery for Data Platforms: RPO/RTO realities for S3 CRR, Iceberg catalog replication, and MSK MirrorMaker 2

### Pillar 4: Tooling & Instrumentation (`tooling-instrumentation`)
- OpenTelemetry for Data Pipelines: Propagating `traceparent` across Kafka headers, Spark jobs, Step Functions, and Airflow tasks
- CloudWatch Embedded Metric Format (EMF) & High-Cardinality Cost Traps: Structured logs-to-metrics without blowing up custom metric bills
- Amazon Managed Prometheus (AMP) & Grafana: Scraping Spark/Kafka/EKS JMX exporters and building golden-signal data dashboards
- Comparing Data Quality Engines: AWS Glue Data Quality (DQDL) vs. PyDeequ vs. Soda vs. Great Expectations vs. dbt tests
- Metadata-Driven Observability: Using Iceberg `snapshots`, `files`, and `manifests` metadata tables for zero-scan freshness & volume checks

### Pillar 5: CI/CD, GitHub Actions & Container Delivery (`cicd-containers`)
- GitHub Actions OIDC to AWS IAM: Eliminating long-lived access keys with scoped `sub` claims, permission boundaries, and reusable workflows
- Blue-Green Deployments on AWS ECS & ALB: Weighted target groups, task draining, database/schema backward compatibility, and instant cutback
- Canary Rollouts on EKS with Argo Rollouts & Metric Gates: Automated promotion/rollback driven by Prometheus/CloudWatch error & lag SLIs
- EKS Autoscaling & Cost/Reliability: Karpenter consolidation, Pod Disruption Budgets (PDBs), topology spread constraints, and Spot fallback
- CI/CD for Data Pipelines & Data Contracts: Automated SQL/dbt/Iceberg schema-diff checks, ephemeral preview branches, and Terraform drift gates
- Container Supply-Chain Security in GitHub Actions: Multi-stage distroless builds, immutable SHA digests, SBOMs, OIDC provenance, and ECR scanning
- Zero-Downtime Expand-and-Contract Migrations: Coordinating microservice ECS/EKS deploys with Kafka schemas and downstream warehouse tables

## Daily Execution Contract (for Automated Runs)

1. Read `aws-data-observability/state.json` and `aws-data-observability/CURRICULUM.md`.
2. Resolve today's date in `America/Los_Angeles` (`YYYY-MM-DD`). If today's date already exists in `state.json`, do not create a duplicate day; repair or summarize the existing day instead.
3. Select the next pillar in rotation (or the best cross-cutting follow-up) and pick an **unseen** topic.
4. Check `review_offsets_days` (`[1, 3, 7, 14, 30]`) against prior days in `state.json`; include up to 2 due recall prompts (1–2 min max) and record covered `review_keys`.
5. Create `aws-data-observability/DayN/` containing:
   - `example.py` — Runnable stdlib-only Python simulation proving the day's core mechanism (MUST execute it and verify output!).
   - `lesson.md` — Structured 20-minute Staff Engineer guide with clear everyday intuition, concrete AWS architecture, runnable code, Staff tradeoffs, 3 scenario questions (with hidden/collapsible answer key), and 1 Staff RFC/design prompt.
   - `lesson.html` — Standalone, zero-dependency, mobile-responsive HTML lesson with an inline SVG diagram, interactive failure-mode/parameter simulator, step-by-step code walkthrough, and interactive quiz with local persistence.
   - `verify.cjs` — Node verification script testing HTML structure, JS simulator execution, quiz answer-key integrity, and links.
6. Update `aws-data-observability/state.json` and `aws-data-observability/index.html` to include `DayN`.
7. Run verification:
   - `python3 aws-data-observability/DayN/example.py`
   - `node aws-data-observability/DayN/verify.cjs`
   - `npm run test:models` (at repository root to guarantee zero regression on existing bundles)
8. Commit and push atomically to `main` (pull --rebase first if remote moved, never force-push).
9. Present a crisp, high-signal daily summary in chat with the key takeaway, links to the new files, and today's Staff challenge question.
