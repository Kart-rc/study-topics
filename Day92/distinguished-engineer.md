# A metric definition change is a contract migration—not a dashboard edit

Distinguished Engineer · Day92 · 15 minutes

Keep old and new metric meanings explicit and use slice-level evidence to decide whether to switch consumers.

## Recall (2 minutes)

<p><a href="../Day24/distinguished-engineer.html">Day24: A migration ends when the old path can be removed</a></p><p>New-system traffic is 100%, but one old dependency remains. Decision?</p><details><summary>Recall first, then reveal the refresher</summary><p>Keep and move the dependency. Cutover percentage alone does not prove removability.</p></details><p><a href="../Day40/distinguished-engineer.html">Day40: When overloaded, finish valuable work before starting expendable work</a></p><p>Capacity is 100; checkout demand is 80 and crawler demand is 50. Priority admission completes what?</p><details><summary>Recall first, then reveal the refresher</summary><p>80 checkout and 20 crawler units. Finish the higher-priority 80, then use the remaining 20.</p></details>

## Understand (4 minutes)

A school fundraiser reports the cash collected at each stall. Next month the treasurer wants the amount left after refunds. Both numbers are useful, but replacing one with the other under the same label makes it look as though sales fell—even if not one sale changed.

A semantic contract says what a number means: the event or grain, units, time basis, filters, grouping fields, and who owns the definition. Moving a formula into a common service can help teams use it consistently. It does not decide whether a change in meaning is compatible. The new net definition should have its own identity; keep gross available for consumers who still need it.

Use the same input snapshot to run both definitions. Ask the owner to explain each expected delta using an independent reference, and check dimensions that can change consumer decisions. Then inventory consumers—dashboards, extracts, notebooks, alerts and agent tools—and move them deliberately. Pin each report to a named definition and either backfill a comparable series or mark a visible break. Don’t compare old gross with new net as if they were the same trend. Recalibrate existing thresholds before switching.

Foundation and case study. dbt Labs’ December 2023 write-up describes publishing common product-launch metrics to different tools. Current documentation. The December 23 Databricks metric-view documentation describes separating measures from grouping fields; dbt’s current YAML migration guide describes changes to how definitions are authored. A format migration and a business-meaning migration are different decisions. The gate below is an original engineering recommendation, not a research finding or a claim that these products enforce it automatically.



On a fixed synthetic settlement date, North, South and West have gross dollars of $120, $80 and $100: $300 total. The independent refund ledger shows $30, $0 and $20, so expected net is $90, $80 and $80: $250 total.

A candidate erroneously swaps the North and West refund amounts. Its net values become $100, $80 and $70. The headline still says $250; North is $10 high and West $10 low. A West escalation rule for net below $75 would fire on the wrong value. Hold the cutover, correct refund attribution, and verify again against the ledger. The expected business delta is net minus gross (−$50 in total); an implementation residual is candidate net minus independently expected net. They answer different questions.



## Read the visual

The reconciliation table holds the independent expectation fixed. With region evidence expanded, the opposite-signed $10 residuals are visible even though their sum is zero. Correcting attribution clears both rows without changing the headline.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this when a semantic-layer change alters which facts count, their date or grain, or a result that drives a threshold or a financial decision.

**Practical example.** On an AWS/Spark settlement platform, run a gross and net metric over the same frozen settlement batch. Reconcile refunds to a ledger not derived from the candidate join. Compare region/day and critical alerts before moving each BI, extract or tool consumer.

**How to decide.** Finance owns the definition and reference checks; the platform team owns the dual run and rollback path; each consuming owner approves their cutover. A true label-only change does not require a second metric calculation, though external aliases can still be part of the contract.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
gross = {'North':120, 'South':80, 'West':100}
ledger = {'North':30, 'South':0, 'West':20}
expected = {r: gross[r] - ledger[r] for r in gross}
expected_total = sum(expected.values())
swapped = {'North':20, 'South':0, 'West':30}
candidate = {r: gross[r] - swapped[r] for r in gross}
total_ok = sum(candidate.values()) == expected_total
residual = {r: candidate[r]-expected[r] for r in gross}
region_ok = all(delta == 0 for delta in residual.values())
fixed = {r: gross[r] - ledger[r] for r in gross}
fixed_residual = {r: fixed[r] - expected[r] for r in gross}
fixed_ok = all(delta == 0 for delta in fixed_residual.values())
```

1. The independent ledger yields $250 net, a legitimate $50 reduction from $300 gross.

   Changed values: `{"gross": {"North": 120, "South": 80, "West": 100}, "ledger": {"North": 30, "South": 0, "West": 20}, "expected": {"North": 90, "South": 80, "West": 80}, "expected_total": 250}`

2. Swapped refunds preserve the total. A headline-only release gate passes.

   Changed values: `{"swapped": {"North": 20, "South": 0, "West": 30}, "candidate": {"North": 100, "South": 80, "West": 70}, "total_ok": true}`

3. North is $10 high and West $10 low. Hold the release even though the net total agrees.

   Changed values: `{"residual": {"North": 10, "South": 0, "West": -10}, "region_ok": false}`

4. The toy repair uses correct ledger attribution. Each row now matches, but consumers still need a deliberate migration.

   Changed values: `{"fixed": {"North": 90, "South": 80, "West": 80}, "fixed_residual": {"North": 0, "South": 0, "West": 0}, "fixed_ok": true}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: Python verifies the toy reconciliation only. The fixed branch uses the same fixture as the reference to illustrate correct attribution; production validation should be independently derived.

## Explore (remaining exploration time)

With the faulty candidate selected, predict what changes when you switch from total-only to region checks. Then select the fix. Which number changes—the $250 headline or the actual attribution?

Open distinguished-engineer.html for the executable model.

Model limits: The browser runs local JavaScript; the highlighted Python trace was executed separately and is replayed, not run in the browser. This uses integer USD, one preaggregated row per region, a frozen date, and an independent reference. Real controls must handle FX, precision, late refunds, duplicates, unknown and missing groups, many-to-many joins, and authorization. A pass proves only the checks selected; it does not authorize release. No dbt, Databricks, Snowflake or vendor queries ran.

## Quiz (4 minutes)

1. The faulty net candidate totals $250, just like the ledger. What does the regional gate find?
   - Pass; equal totals imply equal rows
   - Hold: North +$10 and West −$10 cancel
   - Hold: the expected gross-to-net $50 is itself a defect

2. Why publish gross and net under separate identities while migrating?
   - To avoid moving alert thresholds and inventing a trend break through a silent definition swap
   - Because a semantic layer can serve only one consumer per metric
   - To make reconciliation unnecessary

3. The pilot passes by region on one date. Is that enough if a refund can settle on the next day?
   - Yes, because a regional check proves the date logic
   - Yes, if the view compiles
   - No: agree the time basis and check late refunds across reporting dates

4. Pick a metric used by two teams. Specify the old and new contracts, the independent reference, a slice that can change a decision, and the owner who signs off.
5. Sketch a cutover where history cannot be backfilled. Show how consumers see the series break, where the old definition stays available, and what condition triggers rollback.

<details><summary>Answer key — attempt first</summary>

1. Hold: North +$10 and West −$10 cancel. A candidate residual compares net against independent net. The expected $50 business difference is not a bug.

2. To avoid moving alert thresholds and inventing a trend break through a silent definition swap. Different financial questions need different definitions. A shared service centralizes implementation, not consumer consent or threshold calibration.

3. No: agree the time basis and check late refunds across reporting dates. Matching one snapshot does not verify policy for cross-day refunds. A late-arrival fixture should distinguish order date, settlement date, and as-of reporting rules.

</details>

## Sources

- [dbt Labs: How we built consistent product launch metrics with the dbt Semantic Layer](https://docs.getdbt.com/blog/product-analytics-pipeline-with-dbt-semantic-layer) — First-party case study published December 12, 2023; historical implementation, not current YAML guidance; checked 2026-12-25.
- [Databricks on AWS: Unity Catalog metric views](https://docs.databricks.com/aws/en/uc-semantics/metric-views/) — Official documentation updated December 23, 2026; centralized measure definitions and grouping dimensions; checked 2026-12-25.
- [dbt Developer Hub: Migrate to the latest YAML spec](https://docs.getdbt.com/docs/build/latest-metrics-spec) — Living first-party migration guide; no exact publication date shown. Documents implementation-format and support changes; checked 2026-12-25.
