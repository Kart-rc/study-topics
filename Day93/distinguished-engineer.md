# No lineage edge is not proof of no consumer

Distinguished Engineer · Day93 · 15 minutes

Use static references, observed runs, and missing coverage to make a defensible field-retirement decision.

## Recall (2 minutes)

<p><a href="../Day47/distinguished-engineer.html">Day47: Shorten the longest dependency chain—not the pile of parallel work</a></p><p>Core chain is 12 days and dashboard path is 6. Saving two dashboard days changes launch to?</p><details><summary>Recall first, then reveal the refresher</summary><p>Still day 12. The 12-day dependency chain still controls the finish.</p></details><p><a href="../Day50/distinguished-engineer.html">Day50: A pilot that avoids the hard case proves only the easy case</a></p><p>Which pilot is strongest?</p><details><summary>Recall first, then reveal the refresher</summary><p>The reversible shadow workload covering most capabilities. It balances representative evidence with affordable failure.</p></details>

## Understand (4 minutes)

A building manager checks a week's badge log before closing a side entrance. The weekly log misses the crew that comes only at month-end. A floor plan might find that route, but it can miss a visitor arriving through a manually booked door. Neither record proves nobody needs the entrance.

Data lineage maps how data travels or influences outputs. Static evidence comes from code, query definitions or declarations. Runtime evidence is what an instrumented execution observed. Treat either credible positive as a reason to investigate. Neither a missing static match nor seven quiet days prove absence. Say what was checked, against which deployment and window, and which consumers were not observable.

A Distinguished Engineer can set a shared rule for irreversible changes: known consumers need a verified migration; critical unknown consumers need their coverage gap resolved. Maintain a bounded inventory from registered owners and independent discovery (catalog grants, query logs, export registrations). Make each evidence claim at the matching grain: a read of the table alone does not establish a read of the field, and a filter on the field can matter even if the field isn't selected.

Foundation and current specification. OpenLineage v1.56.0 documents design-time job metadata separately from job runs, and describes column dependencies in a dataset facet. These are evidence types, not a discovery-completeness guarantee. The gate on this page is an original operating recommendation, not a new OpenLineage feature or research result.



A team proposes removing settlements.legacy_status. Its declared inventory has four critical paths. A seven-day runtime sample sees the daily controls job and a dynamically generated analyst query using the field. It misses a month-end control whose checked-in SQL filters on it. A partner export is registered but not instrumented. The combined evidence identifies three affected paths and one unknown—not three affected and one safe.

The cutover team tests the three known paths without the old field, including a replay of the month-end branch. This still leaves the export unknown. Only after the export owner verifies its exact schema and runs a representative fixture with the field removed does the toy gate permit the cutover for this inventory. In an enterprise, record the owners, the proof and expiry for tests, and a rollback route before approval.



## Read the visual

The field sits above its downstream paths. Adding another source of evidence reveals a new confirmed dependency and an unknown path. Verified outcomes clear the blockers, but the result is explicitly scoped to the four registered paths.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this for field removal, type changes, or filter changes on shared datasets that feed periodic, generated, or external workloads.

**Practical example.** For a settlement table built by Spark on AWS after Kafka intake, combine deployed SQL inspection with query/runtime observations and partner extract contracts. Match the catalog, schema, field, and deployed version; rehearse a month-end run rather than waiting for an ordinary weekday.

**How to decide.** Start with critical consumers named by data-product and consuming owners. Require one positive evidence trail per known dependency and a representative test for opaque paths; use a staged deprecation or retain the old field while evidence is missing.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
seen = ['Daily controls', 'Generated analyst query']
coverage_known = False
held = not coverage_known or bool(seen)
static = ['Month-end control']
unknown = ['Partner export']
impacted = seen + static
remaining = impacted + unknown
verified_migrations = impacted.copy()
remaining = [p for p in remaining if p not in verified_migrations]
verified_unaffected = ['Partner export']
remaining = [p for p in remaining if p not in verified_unaffected]
coverage_known = True
held = not coverage_known or bool(remaining)
```

1. Two dependencies appear, but the seven-day window has not established the inventory boundary.

   Changed values: `{"seen": ["Daily controls", "Generated analyst query"], "coverage_known": false, "held": true}`

2. Code adds the month-end path; the registered export has no field-level evidence. Four paths remain unresolved.

   Changed values: `{"static": ["Month-end control"], "unknown": ["Partner export"], "impacted": ["Daily controls", "Generated analyst query", "Month-end control"], "remaining": ["Daily controls", "Generated analyst query", "Month-end control", "Partner export"]}`

3. Three tested migrations are enough to clear those specific dependencies. The unknown export still blocks.

   Changed values: `{"remaining": ["Partner export"], "verified_migrations": ["Daily controls", "Generated analyst query", "Month-end control"]}`

4. After the export owner verifies its contract and fixture, nothing blocks inside the declared inventory.

   Changed values: `{"coverage_known": true, "held": false, "remaining": [], "verified_unaffected": ["Partner export"]}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: The Python trace classifies fixed teaching examples; inventory confidence and proof strength are inputs, not inferred outcomes.

## Explore (remaining exploration time)

Start at seven days of runs. Predict which consumer appears when you add deployed SQL. Next verify three migrations and predict whether the partner export still blocks the cutover. Finally add the export evidence.

Open distinguished-engineer.html for the executable model.

Model limits: The browser executes local JavaScript and replays separate Python snapshots. It does not parse SQL, inspect catalogs or run Spark, Kafka, or OpenLineage. Deployment mismatch, captured query text, dynamic branches, noise, stale tests, unsupported engines, and undiscovered consumers can undermine the decision. GO means the toy policy is satisfied for the declared scope, not proof that no other consumer exists.

## Quiz (4 minutes)

1. Does the missing month-end edge in seven days of runs justify removing the field?
   - Yes, if the daily controls job passed
   - No: the workload may not have run; deployed SQL shows it filters on the field
   - Yes, because the field never appears in the month-end output

2. Three known consumers have migrated, but the export produced no runtime lineage. What is the decision?
   - Go; three green paths outvote one unknown
   - Accept a table-level event as proof the field is not used
   - Hold; resolve or explicitly govern the unknown critical path

3. What would most weaken the final GO conclusion?
   - An unmanaged loader using the same column outside the declared inventory
   - An independent extract test recorded for the current deployment
   - The daily consumer owner documenting the migration

4. For a field you might retire, list three evidence sources, one schedule or engine they can miss, and the consumer owner responsible for closing that gap.
5. Describe a positive lineage edge you would not trust immediately: what namespace, deployment version, timestamp, and actual field behavior would you verify?

<details><summary>Answer key — attempt first</summary>

1. No: the workload may not have run; deployed SQL shows it filters on the field. A filter dependency can affect the result without appearing as an output field, and a short observation window can miss periodic jobs.

2. Hold; resolve or explicitly govern the unknown critical path. The signal gap is an unknown, not proof of safety. The toy policy requires representative verification before this critical path clears.

3. An unmanaged loader using the same column outside the declared inventory. The gate is scoped to observed or inventoried paths. Independent discovery and deprecation telemetry help detect unregistered workloads.

</details>

## Sources

- [OpenLineage: Object Model](https://openlineage.io/docs/spec/object-model/) — Documentation displayed as v1.56.0 at check time; defines design-time JobEvent and runtime RunEvent; checked 2026-12-26.
- [OpenLineage: Column Level Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) — Documentation displayed as v1.56.0; models input-field dependencies and transformation types; checked 2026-12-26.
- [OpenLineage: Apache Spark integration](https://openlineage.io/docs/integrations/spark/) — Documentation displayed as v1.56.0; describes extracting job and dataset metadata from Spark events and dependency graphs; checked 2026-12-26.
