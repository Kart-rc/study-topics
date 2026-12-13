# A shared table format is not a portable platform—test the catalog contract

Distinguished Engineer · Day80 · 15 minutes

Split data-format portability from catalog, storage-access, and governance portability, then require executable evidence for every capability the workload actually needs.

## Recall (2 minutes)

<p><a href="../Day47/distinguished-engineer.html">Day47: Shorten the longest dependency chain—not the pile of parallel work</a></p><p>Core chain is 12 days and dashboard path is 6. Saving two dashboard days changes launch to?</p><details><summary>Recall first, then reveal the refresher</summary><p>Still day 12. The 12-day dependency chain still controls the finish.</p></details><p><a href="../Day19/distinguished-engineer.html">Day19: Build the exit before calling it a two-way door</a></p><p>A pilot has small blast radius, no writes and tested rollback. How should it usually be treated?</p><details><summary>Recall first, then reveal the refresher</summary><p>As a reversible experiment. The return path is practical, so speed and learning can be appropriate. Reversible does not mean risk-free.</p></details>

## Understand (4 minutes)

A standard shipping container can move between ports, but it does not guarantee that every port recognizes the booking, grants crane access, or applies the same customs rules. A shared table format works the same way.

Suppose a Spark platform stores an Iceberg table in S3. A second engine can parse its data files and table metadata. That proves useful data-format portability. It does not yet prove that a new catalog can discover the namespace, load the current table pointer, reject conflicting commits, provide storage access, or preserve the platform's authorization policy.

Make the portability claim layered and testable: files → catalog protocol → storage access → policy parity. The Apache Iceberg table specification standardizes table metadata and requires atomic metadata commits, while noting that the atomic catalog operation itself depends on how the table is tracked. The Iceberg REST protocol adds a common HTTP catalog API, endpoint discovery, commit requirements, and optional access delegation. The project also maintains a REST Compatibility Kit. These are stronger foundations than “both products support Iceberg,” but operational parity still depends on the endpoints, credentials, policies, versions, and semantics your workload uses.

Current development, not a blanket vendor claim. The latest Iceberg REST protocol documentation describes advertised endpoints, server-owned conflict validation, optional multi-table commits, credential vending, remote signing, and idempotency support. This lesson uses those protocol concepts to build an original decision trace; it does not certify any catalog implementation.



A fictional migration keeps s3://lake/orders unchanged while moving the catalog from Atlas-A to Atlas-B. The workload needs five capabilities: read Iceberg files, discover sales.orders, reject a stale concurrent commit, obtain scoped S3 access, and preserve the analyst_read policy.

The team first opens the table metadata and reads rows through a test engine. One of five capabilities is proven: the data plane is portable. Calling the REST configuration and table routes, then forcing a stale commit, proves discovery and conflict handling: three of five. Exercising short-lived storage access reaches four of five. Only after a denied analyst and an allowed analyst produce the same policy outcome on both catalogs does the decision reach five of five.

The point is not that every migration needs exactly five tests. The point is that “portable” must name its scope. A read-only analytics move may stop after read and access evidence. A write platform migration also needs commit semantics. A regulated platform must include policy and audit behavior.



## Read the visual

The visual answers how much of the portability claim has actually been earned. Five fixed gates represent the toy workload's required behaviors. Evidence grows from one green gate for file reads, to three for REST discovery and conflict rejection, to four with storage access, and finally five with policy parity. The layer frontier moves separately, showing why a portable data plane can coexist with a blocked platform migration.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this contract when selecting or migrating an Iceberg catalog, adding a second Spark/Flink/Trino engine, separating storage from a vendor control plane, or claiming that an open table format reduces lock-in.

**Practical example.** Your files stay in S3 while a new catalog endpoint is introduced. Before moving production writers, test namespace discovery, table loading, stale-commit rejection, credential refresh for a long Spark job, and representative allow/deny policies—not only SELECT from one snapshot.

**How to decide.** List the capabilities each workload consumes, classify each as format, catalog, access, or governance, and require observed evidence at the target. Scope the claim honestly: read portable, write portable, or operationally portable. Prefer the standard REST protocol and its compatibility kit where they fit, then add organization-specific security and performance tests.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
required=['files','discover','conflict','access','policy']; evidence=['files']; format_only=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.extend(['discover','conflict']); rest_core=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.append('access'); access_ready=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.append('policy'); full_contract=f"READY {len(evidence)}/{len(required)}"; decision={'format_only':format_only,'rest_core':rest_core,'access_ready':access_ready,'full_contract':full_contract,'evidence':evidence.copy()}
```

1. Reading Iceberg files proves one layer. Four required capabilities still lack evidence.

   Changed values: `{"required": ["files", "discover", "conflict", "access", "policy"], "evidence": ["files"], "format_only": "BLOCKED 1/5"}`

2. REST discovery and stale-commit rejection raise coverage to three of five.

   Changed values: `{"evidence": ["files", "discover", "conflict"], "rest_core": "BLOCKED 3/5"}`

3. Scoped storage access lets the engine reach data and metadata, but policy parity remains untested.

   Changed values: `{"evidence": ["files", "discover", "conflict", "access"], "access_ready": "BLOCKED 4/5"}`

4. Representative allow/deny tests complete this workload's five-capability contract.

   Changed values: `{"evidence": ["files", "discover", "conflict", "access", "policy"], "full_contract": "READY 5/5", "decision": {"format_only": "BLOCKED 1/5", "rest_core": "BLOCKED 3/5", "access_ready": "BLOCKED 4/5", "full_contract": "READY 5/5", "evidence": ["files", "discover", "conflict", "access", "policy"]}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace counts five authored evidence flags. It does not call an Iceberg engine, REST endpoint, compatibility kit, object store, identity provider, or policy system.

## Explore (remaining exploration time)

Move through four evidence states. Predict whether the migration is ready after proving only file reads, REST discovery/commit behavior, storage access, and finally policy parity.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same five fixed requirements as the executed Python replay. It does not start Spark, Flink, Trino, S3, an Iceberg REST server, Atlas-A, or Atlas-B; the two catalog names are fictional. Binary pass/fail boxes omit protocol versions, optional endpoints, latency, scale, branches/tags, views, audit export, credential expiry, retry semantics, and partial failures. Passing the Apache REST Compatibility Kit would establish protocol conformance within its scope, not parity for vendor-specific governance or every workload behavior.

## Quiz (4 minutes)

1. Atlas-B reads the Iceberg files and current snapshot, but no catalog commit or access test has run. What has the evidence proved?
   - Data-format read portability only
   - Full read/write platform portability
   - Equivalent governance and audit behavior

2. Why force a stale concurrent commit during the catalog migration test?
   - To prove the target rejects a write based on an obsolete table state instead of losing a concurrent update
   - To make the S3 files smaller
   - To copy authorization roles automatically

3. Where does REST protocol conformance stop short of the platform portability claim?
   - It does not by itself prove organization-specific policy parity, performance, optional-feature support, or every engine's operational behavior
   - It cannot define any table or namespace endpoints
   - It guarantees that all catalogs use identical internal databases

4. For one table-platform migration, list the capabilities needed by a read-only job and by a production writer. Mark which are format, catalog, access, or governance concerns and name the evidence for each.
5. Write the narrowest portability claim your current evidence supports: file readable, read portable, write portable, or operationally portable. State the next falsifiable test that could expand—or disprove—that claim.

<details><summary>Answer key — attempt first</summary>

1. Data-format read portability only. The file and metadata layer is readable. Catalog mutation, storage access, and policy behavior remain untested.

2. To prove the target rejects a write based on an obsolete table state instead of losing a concurrent update. Iceberg relies on atomic metadata replacement and conflict detection. A happy-path write does not prove the failure behavior.

3. It does not by itself prove organization-specific policy parity, performance, optional-feature support, or every engine's operational behavior. Protocol conformance has a defined scope. Governance semantics and workload-specific operational qualities need separate evidence.

</details>

## Sources

- [Apache Iceberg Table Specification](https://iceberg.apache.org/spec/) — Current Apache Iceberg primary specification checked December 13, 2026. Defines JSON table metadata and atomic metadata commits, while noting that the atomic operation depends on how tables are tracked.; checked 2026-12-13.
- [Apache Iceberg documentation: REST Catalog Protocol](https://iceberg.apache.org/docs/latest/rest-protocol/) — Current official project documentation checked December 13, 2026. Describes endpoint discovery, server-validated commit requirements, optional multi-table commits, credential vending, remote signing, idempotency support, and other protocol capabilities.; checked 2026-12-13.
- [Apache Iceberg REST Catalog OpenAPI specification](https://github.com/apache/iceberg/blob/main/open-api/rest-catalog-open-api.yaml) — Current primary specification on the Apache Iceberg repository checked December 13, 2026. Defines the REST Catalog API and advertised endpoint configuration.; checked 2026-12-13.
- [Apache Iceberg OpenAPI README: REST Compatibility Kit](https://github.com/apache/iceberg/blob/main/open-api/README.md) — Current primary project documentation checked December 13, 2026. Documents the REST Compatibility Kit as tests that can run against a server implementing the REST specification.; checked 2026-12-13.
