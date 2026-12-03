# A breaking API diff is not a migration plan—find the consumers

Distinguished Engineer · Day69 · 15 minutes

Combine compatibility, observed symbol use, consumer criticality, and evidence quality before deciding whether to release, deprecate, or coordinate a migration.

## Recall (2 minutes)

<p><a href="../Day37/distinguished-engineer.html">Day37: Match decision process to reversal cost</a></p><p>A change is flag-protected and rolls back in five minutes for one team. Default process?</p><details><summary>Recall first, then reveal the refresher</summary><p>A local guarded experiment with evidence. Reversible choices should not inherit one-way-door ceremony.</p></details><p><a href="../Day41/distinguished-engineer.html">Day41: Failover buys continuity; failback must reconcile the writes made while away</a></p><p>Recovery accepted 27 writes. Primary has not reverse-synced. Immediate cutback exposes what?</p><details><summary>Recall first, then reveal the refresher</summary><p>A 27-write gap. The original primary lacks recovery-period writes.</p></details>

## Understand (4 minutes)

A city closes one bridge lane. The construction plan proves the lane will disappear; it does not say which school buses, ambulances, or commuters depend on it. You need both the map change and current traffic evidence.

An API compatibility checker answers what contract changed. A dependency graph estimates which repositories declare the library. A semantic usage index asks which consumers reference the exact changed symbol. None is a migration plan alone. A Distinguished Engineer brings the signals together, shows their coverage and freshness, segments critical consumers, and makes the release choice while alternatives are still open.



A synthetic library removes Client#getLegacyValue(Request). The diff is backward-incompatible. Thirty-one repositories declare the library, but that is only reach. A fresh semantic index covers 74 of 80 enrolled repositories and finds 17 exact callers; four serve tier-1 workloads. The decision is not “major version, ship.” Keep the old method deprecated, publish the replacement, migrate the four tier-1 consumers first, then work through the other 13 callers before removal.

If a later query reports zero callers while only 48 repositories are indexed and the snapshot is 21 days old, the decision changes to refresh the evidence. Zero observed references means only that the available index found none.



## Read the visual

The evidence ladder answers four different questions without collapsing them: did the contract break, which repositories declare the library, which indexed repositories reference the exact symbol, and how trustworthy is that observation? The stale-zero state deliberately displays 0 references beside 60% coverage so the denominator cannot disappear.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use consumer-impact evidence before changing shared libraries, Protobuf schemas, SDKs, platform APIs, or data contracts used across independently deployed repositories and teams.

**Practical example.** Your platform wants to remove a deprecated Spark transformation helper or rename a Protobuf field, but teams upgrade on different schedules and some critical call sites sit behind wrappers or generated code.

**How to decide.** First classify compatibility, then measure declared reach and exact observed use. Segment critical consumers and expose index coverage, freshness, and blind spots. For a small coordinated estate, direct owner confirmation and consumer builds may be simpler than operating a semantic index.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
change={'symbol':'Client#getLegacyValue(Request)','compatibility':'breaking'}
reach={'enrolled_repositories':80,'manifest_dependents':31}
observed={'indexed_repositories':74,'exact_references':17,'tier1_repositories':4,'fresh_hours':18}
decision={'action':'retain and deprecate','migration_scope':17,'release_gate':'4 tier-1 consumers migrated'}
```

1. Classify the contract change without pretending that compatibility reveals consumer impact.

   Changed values: `{"change": {"symbol": "Client#getLegacyValue(Request)", "compatibility": "breaking"}}`

2. Add declared reach: useful for scoping, but still broader than exact usage.

   Changed values: `{"reach": {"enrolled_repositories": 80, "manifest_dependents": 31}}`

3. Add inspectable usage evidence, criticality, coverage, and freshness.

   Changed values: `{"observed": {"indexed_repositories": 74, "exact_references": 17, "tier1_repositories": 4, "fresh_hours": 18}}`

4. Choose a migration sequence that matches observed impact while keeping the producer accountable for release.

   Changed values: `{"decision": {"action": "retain and deprecate", "migration_scope": 17, "release_gate": "4 tier-1 consumers migrated"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace models a release decision with synthetic data. It does not parse APIs, index code, build consumers, or prove runtime safety.

## Explore (remaining exploration time)

Move from API diff to dependency reach, exact references, and a stale-zero boundary. Before revealing each state, predict what it proves, what it cannot prove, and the proportionate release action.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local teaching model, not Netflix Quasar and not a scan of real repositories. Its 80 enrolled repositories, 31 declared dependents, 17 exact references, tiers, and freshness values are synthetic. Semantic indexes can miss reflection, configuration, dynamic loading, stale branches, unsupported languages, generated code relationships, or incomplete submissions. Consumer builds, owner confirmation, staged releases, telemetry, and rollback may still be required.

## Quiz (4 minutes)

1. A compatibility checker flags a removed method, but no consumer analysis has run. What can you conclude?
   - The public contract is breaking; the observed blast radius is still unknown
   - No consumer uses it
   - A major version automatically makes release safe

2. Why is a manifest dependency graph weaker than an exact-symbol reference index for this decision?
   - It shows declared library reach, not whether code calls the changed method
   - Manifest files never contain versions
   - Exact-symbol indexes prove runtime behavior

3. The index finds zero references, but coverage is 60% and snapshots are 21 days old. What is the safest next action?
   - Refresh indexes and use other evidence before removal
   - Remove immediately because zero is definitive
   - Keep the API forever

4. Choose one shared library, schema, or platform API you own. Define its compatibility check, declared-consumer source, exact-usage evidence, and critical-consumer tier.
5. Write the evidence-quality fields that must travel with a zero-impact result. Which blind spot requires consumer builds, owner confirmation, telemetry, or a canary?

<details><summary>Answer key — attempt first</summary>

1. The public contract is breaking; the observed blast radius is still unknown. Compatibility classifies the contract change. It does not identify callers, versions, criticality, or migration work.

2. It shows declared library reach, not whether code calls the changed method. A declared dependency may never invoke the removed entry point. Semantic references narrow the work list, while still not proving every runtime path.

3. Refresh indexes and use other evidence before removal. Weak evidence cannot support a clean-impact claim. Refresh, inspect blind spots, and choose proportionate consumer validation.

</details>

## Sources

- [Netflix Technology Blog: Beyond API Compatibility—Measuring the Blast Radius of Library Changes](https://netflixtechblog.com/beyond-api-compatibility-building-a-tool-to-measure-the-blast-radius-of-library-changes-9474f2fd4f90) — Recent primary engineering case; published October 23, 2026. Separates compatibility from observed reach, describes semantic symbol indexing across repositories, exposes coverage/freshness limits, and keeps the producer responsible for release decisions.; checked 2026-12-02.
- [Semantic Versioning 2.0.0](https://semver.org/) — Primary specification foundation. Defines a major-version increment for backward-incompatible public API changes; it communicates contract change but does not supply consumer-impact evidence.; checked 2026-12-02.
- [GitHub Docs: How the dependency graph recognizes dependencies](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-graph-data) — Maintained primary documentation. Explains manifest, lock-file, build-resolution, and submitted dependency snapshots, including limits on inferred transitive dependencies.; checked 2026-12-02.
