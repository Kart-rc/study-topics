# Deletion is a graph traversal—not a DELETE statement

Distinguished Engineer · Day83 · 15 minutes

Turn a deletion request into an accountable disposition for every reachable copy, without confusing a 404, a tombstone, or scheduled maintenance with proven physical erasure.

## Recall (2 minutes)

<p><a href="../Day36/distinguished-engineer.html">Day36: An owner needs a decision right, not just a name</a></p><p>A platform catalog names an owner but lists no authority. What is missing?</p><details><summary>Recall first, then reveal the refresher</summary><p>The decisions that owner may take. Ownership must connect to action.</p></details><p><a href="../Day43/distinguished-engineer.html">Day43: Steer common work, block catastrophic work, and recover the rest</a></p><p>A public bucket is always forbidden and machine-detectable. Best primary control?</p><details><summary>Recall first, then reveal the refresher</summary><p>A hard guardrail. A deterministic catastrophic condition should be blocked before it crosses the boundary.</p></details>

## Understand (4 minutes)

Shredding the invoice in the front-desk drawer does not remove its scan from email, the archive box, or last night's backup. A data-platform deletion has the same shape. The serving table is only one place where a customer record may live.

Start with a deletion graph: the requested identity is the root, and each retained representation is a node. For acct-42, the graph includes a serving row, the current S3 key, an older S3 version, an Iceberg snapshot that still references a data file, a Kafka compacted record, and a backup copy. The graph is complete only when discovery covers the systems that can reproduce or reveal the data.

Give every node a disposition: removed, hidden now, scheduled for cleanup, retained by an explicit policy, or blocked. “Accounted for” is not the same as “physically purged.” In a versioned S3 bucket, a normal delete can add a delete marker while prior versions remain. Iceberg data files remain while a snapshot still references them. A Kafka tombstone participates in asynchronous log compaction. A locked backup may have to remain until its retention boundary.

Foundation. These are established lifecycle mechanics, not a claim of a new deletion primitive. Current guidance. NIST SP 800-88 Rev. 2, published in 2025 and updated in 2026, frames sanitization as a program with evidence appropriate to the medium and required effort. Architecture claim. A Distinguished Engineer should make the cross-system completion contract explicit: what became inaccessible, what is queued, what must legally remain, what evidence exists, and who owns every unresolved edge.



A synthetic request asks the platform to delete acct-42. A SQL DELETE removes the serving row. An S3 delete without a version ID makes the current key return as deleted, but the older version is still a separate node. The Iceberg row-level change creates table state in which current reads omit the record, while old snapshots can still reference old files. A Kafka tombstone says the latest value for the key is null, but the cleaner removes old values asynchronously. The backup remains under a 30-day retention rule.

The first response—“the DELETE succeeded”—accounts for one of six nodes. Adding the S3 delete marker accounts for two, but a 404 is not evidence that the prior version is gone. Lifecycle expiration, snapshot expiration, and compaction give three more nodes explicit scheduled dispositions. The final backup node is not silently called deleted: it is recorded as retained_until_2027-01-15 with an owner and follow-up.

The completion result is therefore 6/6 nodes accounted for, 0 unresolved, not yet physically purged. That statement is narrower and more useful than “done.” It supports an audit trail without promising synchronous erasure that the underlying systems do not provide.



## Read the visual

The visual answers which retained representations have a defensible disposition. A central acct-42 request fans out to six nodes. The SQL-only state accounts for one. The delete-marker state accounts for two but leaves the prior S3 version red. Maintenance turns three more nodes blue because cleanup is scheduled, not proven complete. The final state turns the backup purple—explicitly retained—so the graph reaches 6/6 accounted without claiming every byte is gone.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use a deletion graph when one identity can survive in versioned objects, table snapshots, compacted logs, caches, replicas, exports, or backups after the serving record disappears.

**Practical example.** For an AWS data platform, resolve an account ID through the operational database, S3 version inventory, Iceberg snapshot/file references, Kafka keys, downstream extracts, and backup catalog. Attach the platform-specific evidence and deadline to each edge.

**How to decide.** Use a simple direct delete only when the data really has one authoritative copy and no recovery path. Otherwise define discovery scope, node dispositions, deadlines, evidence, and escalation owners. Report logical inaccessibility, cleanup scheduling, retention, and verified sanitization as different states; never collapse them into one green check.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
nodes=['serving_row','s3_current','s3_prior','iceberg_snapshot','kafka_key','backup']; dispositions={}; statement={'accounted':0,'unresolved':len(nodes)}
dispositions.update(serving_row='removed',s3_current='delete_marker'); front_door={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions)}
dispositions.update(s3_prior='lifecycle_scheduled',iceberg_snapshot='expiration_scheduled',kafka_key='tombstone_compaction_scheduled'); maintenance={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions),'scheduled':3}
dispositions['backup']='retained_until_2027-01-15'; contract={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions),'scheduled_or_retained':4,'claim':'accountable_not_physically_purged'}; decision={'statement':statement,'front_door':front_door,'maintenance':maintenance,'contract':contract,'dispositions':dispositions}
```

1. The request starts with six known representations and no dispositions.

   Changed values: `{"nodes": ["serving_row", "s3_current", "s3_prior", "iceberg_snapshot", "kafka_key", "backup"], "dispositions": {}, "statement": {"accounted": 0, "unresolved": 6}}`

2. The row is removed and the current S3 view is hidden. Four nodes remain unresolved.

   Changed values: `{"dispositions": {"serving_row": "removed", "s3_current": "delete_marker"}, "front_door": {"accounted": 2, "unresolved": 4}}`

3. Three asynchronous cleanup mechanisms now have explicit dispositions; the backup is still missing.

   Changed values: `{"dispositions": {"serving_row": "removed", "s3_current": "delete_marker", "s3_prior": "lifecycle_scheduled", "iceberg_snapshot": "expiration_scheduled", "kafka_key": "tombstone_compaction_scheduled"}, "maintenance": {"accounted": 5, "unresolved": 1, "scheduled": 3}}`

4. All six nodes are accounted for. The backup is retained explicitly, so the result does not claim physical purge.

   Changed values: `{"dispositions": {"serving_row": "removed", "s3_current": "delete_marker", "s3_prior": "lifecycle_scheduled", "iceberg_snapshot": "expiration_scheduled", "kafka_key": "tombstone_compaction_scheduled", "backup": "retained_until_2027-01-15"}, "contract": {"accounted": 6, "unresolved": 0, "scheduled_or_retained": 4, "claim": "accountable_not_physically_purged"}, "decision": {"statement": {"accounted": 0, "unresolved": 6}, "front_door": {"accounted": 2, "unresolved": 4}, "maintenance": {"accounted": 5, "unresolved": 1, "scheduled": 3}, "contract": {"accounted": 6, "unresolved": 0, "scheduled_or_retained": 4, "claim": "accountable_not_physically_purged"}, "dispositions": {"serving_row": "removed", "s3_current": "delete_marker", "s3_prior": "lifecycle_scheduled", "iceberg_snapshot": "expiration_scheduled", "kafka_key": "tombstone_compaction_scheduled", "backup": "retained_until_2027-01-15"}}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace updates a dictionary over six authored nodes. It does not discover copies, invoke platform deletion APIs, wait for maintenance, inspect media, or prove sanitization.

## Explore (remaining exploration time)

Move acct-42 from one SQL delete through the S3 marker and asynchronous maintenance steps to a six-node disposition contract. Predict which copies are merely hidden, still unresolved, or explicitly retained.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same six authored nodes as the executed Python replay. It does not call a database, S3, Iceberg, Kafka, a backup vault, or a legal-hold service. An accounted node may still contain recoverable bytes. The model omits replicas, caches, search indexes, logs, derived aggregates, external shares, encryption-key destruction, multi-region lag, failed maintenance jobs, discovery false negatives, and proof collection. Real deletion scope depends on data classification, contracts, applicable law, storage media, retention rules, and approved sanitization procedures.

## Quiz (4 minutes)

1. The current S3 key for acct-42 returns as deleted after a normal delete in a versioned bucket. What has that proven?
   - The current key is hidden by a delete marker; a noncurrent version may still remain
   - Every version and backup is physically erased
   - Kafka compaction has completed

2. Why can an Iceberg row delete leave old bytes reachable?
   - An older snapshot can still reference the data file until snapshot expiration makes the file unreferenced
   - Iceberg never supports deletes
   - The Kafka tombstone restores the file

3. A backup copy is under an approved retention lock. What is the defensible disposition?
   - Record it as retained until the boundary with an owner and follow-up; do not call it purged
   - Omit it from the deletion graph
   - Report physical erasure because serving reads fail

4. Draw the deletion graph for one customer identifier in your platform. Include at least one serving copy, versioned object or snapshot, event/log copy, downstream derivative, and backup. Give each node a disposition and evidence owner.
5. Write the completion statement you would expose to support or compliance. Separate inaccessible-now, cleanup-scheduled, retained-by-policy, blocked, and verified-sanitized states; name one claim your evidence cannot support.

<details><summary>Answer key — attempt first</summary>

1. The current key is hidden by a delete marker; a noncurrent version may still remain. A delete marker changes the current view. Permanent deletion of an older version is a separate action or lifecycle outcome.

2. An older snapshot can still reference the data file until snapshot expiration makes the file unreferenced. Iceberg preserves snapshots for isolation, time travel, and rollback. Files are eligible for deletion only when retained snapshots no longer reference them.

3. Record it as retained until the boundary with an owner and follow-up; do not call it purged. An explicit retained state keeps the request accountable without making a false erasure claim.

</details>

## Sources

- [Amazon S3 User Guide: Deleting object versions from a versioning-enabled bucket](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html) — Current AWS primary documentation checked December 16, 2026. A delete without a version ID adds a delete marker and retains the prior object as a noncurrent version; permanent version deletion is separate.; checked 2026-12-16.
- [Apache Iceberg: Maintenance](https://iceberg.apache.org/docs/latest/maintenance/) — Current Apache Iceberg primary documentation checked December 16, 2026. Snapshots accumulate until expiration, and data files are not deleted while a retained snapshot still references them.; checked 2026-12-16.
- [Apache Kafka: Design—log compaction](https://kafka.apache.org/design/) — Current Apache Kafka primary documentation checked December 16, 2026. A null-valued record is a tombstone; compaction and tombstone retention are asynchronous log-lifecycle mechanisms.; checked 2026-12-16.
- [Apache Kafka 4.3: Topic configuration](https://kafka.apache.org/43/generated/topic_config.html) — Apache Kafka 4.3 primary configuration reference checked December 16, 2026. The delete.retention.ms setting controls how long tombstones are retained for compacted topics.; checked 2026-12-16.
- [NIST SP 800-88 Rev. 2: Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final) — NIST primary guidance published September 2025, with a planning-note update dated July 17, 2026; checked December 16, 2026. It describes an enterprise media-sanitization program and evidence appropriate to the media and risk.; checked 2026-12-16.
