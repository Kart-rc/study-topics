# A code rollback is not a state rollback—make old readers survive new values

Distinguished Engineer · Day79 · 15 minutes

Separate compute rollback from durable-state recovery, then sequence readers before writers so the rollback target can safely consume values already written by the new release.

## Recall (2 minutes)

<p><a href="../Day41/distinguished-engineer.html">Day41: Failover buys continuity; failback must reconcile the writes made while away</a></p><p>Recovery accepted 27 writes. Primary has not reverse-synced. Immediate cutback exposes what?</p><details><summary>Recall first, then reveal the refresher</summary><p>A 27-write gap. The original primary lacks recovery-period writes.</p></details><p><a href="../Day45/distinguished-engineer.html">Day45: During an incident, one person commands while another changes the system</a></p><p>Who should apply operational changes in the described incident?</p><details><summary>Recall first, then reveal the refresher</summary><p>The Ops group coordinated with the Incident Commander. A single operating lane reduces conflicting changes while command retains the high-level state.</p></details>

## Understand (4 minutes)

Replacing a restaurant menu does not remove orders already sent to the kitchen. A software rollback has the same limit: it can restore yesterday's code while leaving today's database rows, Kafka records, files, and checkpoints in place.

Suppose a replay service v2 understands two stored statuses: PENDING and READY. Version v3 starts writing READY_V2. Rolling the pods back to v2 changes the code, but the row still contains READY_V2. The old reader now fails with UNKNOWN_STATUS. The deployment tool did exactly what it promised; the recovery design promised too much.

The safer sequence is expand → write → contract. First deploy a compatible reader, v2.5, that accepts both old and new values but still writes the old value. Next allow v3 to write READY_V2. Keep v2.5 as the rollback target while the new value can exist. Only after the rollback window and old consumers are gone should the platform remove legacy support. Current official guidance. AWS recommends that data-store changes let previous software versions coexist and says readers normally precede writers during roll-forward. AWS Amplify's current rollback documentation explicitly warns that traffic rollback does not undo migrations. Inference. A Kubernetes Deployment rollback restores a prior workload revision; paired with the AWS state guidance, that means external durable state needs its own recovery contract.



Order 42 begins as {status: READY}. Directly deploying v3 changes the durable row to {status: READY_V2}. The new code reads it successfully. An unrelated latency regression then triggers kubectl rollout undo, restoring v2 pods. The row does not travel backward with the pods, so v2 crashes when it reads Order 42.

In the safe path, v2.5 is deployed first. It reads READY and READY_V2, mapping both to the same business meaning, but it keeps writing READY. After coexistence and rollback tests pass, v3 begins writing READY_V2. If v3 must be removed, traffic returns to v2.5—not v2—and Order 42 remains readable.

This does not magically reverse the new state. It keeps service available while the team chooses a forward fix, a compensating migration, or a tested restore. The deployment contract must name both the code target and the state recovery path.



## Read the visual

The visual answers what survives when code rolls back. It keeps the durable Order 42 row in the center while the writer and reader versions change around it. Direct v3-to-v2 rollback leaves READY_V2 in the row and produces UNKNOWN_STATUS. The reader-first path substitutes v2.5 as the rollback target, so the same persisted value remains readable. The compatibility matrix makes the one failing version/value pair explicit.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this sequencing whenever a release changes a durable representation: database columns or enum values, Kafka/Protobuf fields, S3 object layouts, Delta table schemas, Spark checkpoints, cache encodings, or workflow state.

**Practical example.** A Kafka replay worker introduces a new status value. Before any producer emits it, every reader—including the declared rollback version, replay jobs, and support tools—must tolerate that value or the release must include a state compensation plan.

**How to decide.** Inventory what the new version can persist, identify every reader and rollback target, and test mixed-version plus rollback states. Use reader-first additive change when semantics can coexist. If the change destroys information, triggers irreversible side effects, or changes meaning, treat rollback as forward recovery or restore—not a pod-version switch.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
accepted={'v2':{'PENDING','READY'},'v2.5':{'PENDING','READY','READY_V2'},'v3':{'PENDING','READY','READY_V2'}}; row={'order_id':42,'status':'READY'}; baseline='READS '+row['status'] if row['status'] in accepted['v2'] else 'UNKNOWN_STATUS'
row['status']='READY_V2'; new_reader='READS '+row['status'] if row['status'] in accepted['v3'] else 'UNKNOWN_STATUS'
direct_rollback='READS '+row['status'] if row['status'] in accepted['v2'] else 'UNKNOWN_STATUS'
expanded_rollback='READS AS READY' if row['status'] in accepted['v2.5'] else 'UNKNOWN_STATUS'; decision={'baseline':baseline,'after_v3_write':new_reader,'direct_rollback':direct_rollback,'reader_first_rollback':expanded_rollback,'state_after_rollback':row['status']}
```

1. The baseline reader and stored value use the same contract.

   Changed values: `{"row": {"order_id": 42, "status": "READY"}, "baseline": "READS READY"}`

2. v3 writes a new durable value. It remains after this process exits.

   Changed values: `{"row": {"order_id": 42, "status": "READY_V2"}, "new_reader": "READS READY_V2"}`

3. Rolling compute directly back to v2 does not rewrite the row. The old reader fails.

   Changed values: `{"direct_rollback": "UNKNOWN_STATUS"}`

4. The pre-deployed v2.5 reader survives both formats. State is still READY_V2, so recovery remains a separate decision.

   Changed values: `{"expanded_rollback": "READS AS READY", "decision": {"baseline": "READS READY", "after_v3_write": "READS READY_V2", "direct_rollback": "UNKNOWN_STATUS", "reader_first_rollback": "READS AS READY", "state_after_rollback": "READY_V2"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace checks a fixed compatibility matrix for one synthetic row. It does not execute a Kubernetes rollback, database migration, Kafka producer/consumer, restore, or compensation workflow.

## Explore (remaining exploration time)

Predict the stored value and read result through a baseline, a direct v3 write, a broken rollback to v2, and a safe rollback to the pre-deployed v2.5 reader.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed states as the executed Python replay. It does not run Kubernetes, EKS, Kafka, RDS, Amplify, or a migration tool. One enum value stands in for much harder changes. A tolerant parser is insufficient when the new value has different business semantics, a destructive migration has removed information, an external payment or email already happened, replication cannot carry the change, or old consumers exist outside your inventory. Those cases require explicit compensation, restore, dual-write/backfill, versioned contracts, or a forward fix with rehearsed operational steps.

## Quiz (4 minutes)

1. v3 has written READY_V2 for Order 42. The deployment rolls pods directly back to v2. What happens?
   - v2 reads READY_V2 and returns UNKNOWN_STATUS
   - The database automatically changes READY_V2 back to READY
   - The row disappears with the v3 pod

2. Why deploy v2.5 before allowing v3 to write READY_V2?
   - It makes the declared rollback target able to read both old and new durable values before those values appear
   - It makes Kubernetes roll back the database
   - It prevents v3 from ever writing

3. Where does this compatible-reader pattern stop being enough?
   - When the change destroys information, changes semantics, causes irreversible side effects, or leaves unknown consumers outside the compatibility window
   - Whenever the deployment has more than one pod
   - Only when the status name contains an underscore

4. Choose one production release that writes durable state. Name the prior code target, every value the new writer can leave behind, and the evidence that the prior target can consume those values.
5. Draft an expand → write → contract sequence for a Kafka schema, Delta table, or workflow-state change. State the point after which old code is no longer a valid rollback target and the recovery path from then on.

<details><summary>Answer key — attempt first</summary>

1. v2 reads READY_V2 and returns UNKNOWN_STATUS. The rollout changes compute. The durable row keeps the new value, and v2 does not understand it.

2. It makes the declared rollback target able to read both old and new durable values before those values appear. Reader-first expansion creates a coexistence window. New writes start only after the fallback reader can survive them.

3. When the change destroys information, changes semantics, causes irreversible side effects, or leaves unknown consumers outside the compatibility window. Syntax tolerance protects only compatible representations. Irreversible effects and semantic changes need compensation, restore, or forward recovery.

</details>

## Sources

- [AWS DevOps Guidance: Ensure backwards compatibility for data store and schema changes](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.ads.5-ensure-backwards-compatibility-for-data-store-and-schema-changes.html) — Current official AWS guidance checked December 12, 2026. Recommends coexistence of old and new structures, tests fractional deployment/full deployment/rollback, and describes readers-before-writers during roll-forward.; checked 2026-12-12.
- [AWS Amplify documentation: Create an instant rollback](https://docs.aws.amazon.com/amplify/latest/userguide/instant-rollback.html) — Current official AWS documentation checked December 12, 2026. Explicitly states that rollback changes the served deployment but does not undo backend migrations; a new migration or restore is needed for state recovery.; checked 2026-12-12.
- [Kubernetes documentation: Update a Deployment Without Downtime](https://kubernetes.io/docs/tasks/run-application/update-deployment-rolling/) — Current upstream documentation, last modified March 15, 2026 and checked December 12, 2026. Documents rollout undo as restoration of an earlier Deployment revision retained in ReplicaSets. The lesson's distinction between workload revision and external state is an inference when combined with the AWS state guidance.; checked 2026-12-12.
- [Amazon RDS documentation: Best practices for blue/green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments-best-practices.html) — Current official AWS documentation checked December 12, 2026. Warns that green writes can create replication conflicts or unintended production data and recommends replication-compatible schema changes.; checked 2026-12-12.
