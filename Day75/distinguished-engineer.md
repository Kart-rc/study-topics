# Store the destination—let reconciliation survive the route

Distinguished Engineer · Day75 · 15 minutes

Separate durable intent from observed state and make each reconcile safe to repeat, so crashes, duplicate events, and drift converge instead of compounding.

## Recall (2 minutes)

<p><a href="../Day45/distinguished-engineer.html">Day45: During an incident, one person commands while another changes the system</a></p><p>Who should apply operational changes in the described incident?</p><details><summary>Recall first, then reveal the refresher</summary><p>The Ops group coordinated with the Incident Commander. A single operating lane reduces conflicting changes while command retains the high-level state.</p></details><p><a href="../Day17/distinguished-engineer.html">Day17: Automation payback: include the work that remains</a></p><p>24 build hours; 3 net hours saved weekly. When is effort equal?</p><details><summary>Recall first, then reveal the refresher</summary><p>Week 8. 24/3 = 8. Counting all 5 manual hours as savings ignores remaining work.</p></details>

## Understand (4 minutes)

Imagine asking a hotel desk to keep three shuttle buses running. A fragile process remembers only the command “add one bus.” If the clerk calls the depot, loses the confirmation, and repeats the command, four buses arrive. A steadier process records the destination—three buses should be running—then repeatedly compares that intent with reality.

That second process is a reconciliation loop. It stores desired state, reads current state, applies only the difference, and reports observed state separately. The loop must be safe to run again: after a crash or duplicate event, it reads reality before acting. This is level-based control—reason about where the system should be now—not a brittle replay of every event that may or may not have been acknowledged.

Foundation. Kubernetes controllers move current state toward a durable desired state, and Kubernetes objects separate spec (intent) from status (observation). Recent implementation guidance. A July 2026 Kubernetes engineering article explains that controller caches are eventually consistent and therefore Reconcile must be idempotent and read current state. That is an implementation lesson, not a guarantee that every external API is idempotent.



A synthetic Kafka replay service should run three EKS workers. Reality begins with two workers.

An imperative queue contains ADD_WORKER. The command creates worker w3, but the process crashes before acknowledging the command. The queue delivers it again and creates w4. The control plane now has four workers because the retry repeated an action rather than re-evaluating the goal.

A reconciler stores spec.workers = 3. It sees two workers and creates one. If it crashes before updating status.workers, the next run reads the actual three workers and performs no external write; it only repairs status. Later, if a worker disappears and actual state falls to two, another run creates one replacement. The destination survives both the lost acknowledgement and later drift.



## Read the visual

The visual keeps the target of three workers fixed while changing how the system represents work. The command path retains an unacknowledged action and overshoots to four on retry. The reconciliation path retains the destination, re-reads three actual workers after the crash, performs zero external writes, repairs status, and later restores a lost worker from two back to three.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use reconciliation for long-lived resources whose reality can change independently: EKS workers, Kafka connectors, schema registrations, data-product grants, replication policies, or cloud resources managed across delayed and retrying APIs.

**Practical example.** A data-platform control plane keeps three replay workers available. Operators change the desired count, EKS reports the actual count, and the controller records readiness without treating a stale status field as proof of reality.

**How to decide.** Persist a small desired state, define authoritative ownership, observe the external system, calculate a bounded delta, and make each external mutation idempotent or uniquely keyed. Keep status as evidence—not another source of intent. Use one-shot commands for genuinely transient actions, not for durable invariants that must survive drift.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
target=3; actual=2; command='ADD_WORKER'; actual+=1; command_ack=False; crash_after_effect=True
if not command_ack: actual+=1
imperative_result={'target':target,'actual':actual,'external_writes':2,'outcome':'overshoot'}
desired=3; actual=2; reported_status=2; actual+=desired-actual; crash_before_status=True; delta_on_retry=desired-actual; actual+=delta_on_retry; reported_status=actual; reconciled={'desired':desired,'actual':actual,'status':reported_status,'retry_external_writes':delta_on_retry}
actual-=1; observed_after_drift=actual; replacement_delta=desired-actual; actual+=replacement_delta; decision={'desired':desired,'observed_after_drift':observed_after_drift,'replacement_delta':replacement_delta,'final_actual':actual,'principle':'recompute from current state'}
```

1. The imperative command creates the third worker, but its acknowledgement is lost. The external effect and queue state disagree.

   Changed values: `{"target": 3, "actual": 3, "command": "ADD_WORKER", "command_ack": false, "crash_after_effect": true}`

2. Redelivery repeats the action and creates a fourth worker. The command does not carry the final invariant.

   Changed values: `{"actual": 4, "imperative_result": {"target": 3, "actual": 4, "external_writes": 2, "outcome": "overshoot"}}`

3. The first reconcile creates one worker. After the status-write crash, the retry reads actual count three, computes a zero delta, and only repairs status.

   Changed values: `{"actual": 3, "desired": 3, "reported_status": 3, "crash_before_status": true, "delta_on_retry": 0, "reconciled": {"desired": 3, "actual": 3, "status": 3, "retry_external_writes": 0}}`

4. When a worker later disappears, durable intent remains. The next loop observes two and creates exactly one replacement.

   Changed values: `{"observed_after_drift": 2, "replacement_delta": 1, "decision": {"desired": 3, "observed_after_drift": 2, "replacement_delta": 1, "final_actual": 3, "principle": "recompute from current state"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace mutates one integer and records deterministic states. It does not call Kubernetes, EKS, Kafka, ACK, or an eventually consistent cache, and it does not prove correctness under concurrent controllers.

## Explore (remaining exploration time)

Step through a lost acknowledgement, an unsafe command retry, a safe reconcile retry, and later drift repair. Predict the worker count before revealing each state.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed worker states used in the executed Python replay. It is not a Kubernetes controller, ACK, EKS, or Kafka. It assumes one controller owns one integer target and that listing workers is accurate. Real systems must handle stale caches, concurrent reconcilers, partial external writes, rate limits, ownership conflicts, deletions, finalizers, API errors, and resources whose mutations cannot be made idempotent. Reconciliation gives repeated opportunities to converge; it does not provide atomicity or instant consistency.

## Quiz (4 minutes)

1. The ADD_WORKER call created w3, but the process crashed before acknowledging the command. What can a blind retry do?
   - Create w4 and overshoot the intended count
   - Prove that w3 never existed
   - Atomically roll back the external worker

2. Why does the reconciler perform no external write after the same crash?
   - It reads actual count 3, compares it with desired count 3, and finds no delta
   - It trusts the stale status count of 2
   - It discards the desired state after the first attempt

3. Where does this model stop being sufficient?
   - When observations are stale, ownership is concurrent, or external mutations are not idempotent
   - Whenever desired and actual values are equal
   - Only when the controller uses a queue

4. Choose one imperative operation in your platform—such as add consumer, grant access, or register schema. Rewrite it as desired state, observed state, a bounded delta, and a status condition.
5. Describe the hardest failure window in that reconciler: what external effect can succeed before local status is saved, how the retry discovers reality, and which key or precondition prevents a duplicate effect.

<details><summary>Answer key — attempt first</summary>

1. Create w4 and overshoot the intended count. The queue knows delivery, not the external effect. Repeating the action can create another worker.

2. It reads actual count 3, compares it with desired count 3, and finds no delta. A safe retry re-observes reality. Status can then be repaired without changing the external system.

3. When observations are stale, ownership is concurrent, or external mutations are not idempotent. Production reconciliation needs ownership, concurrency control, retry policy, and idempotent or uniquely keyed effects.

</details>

## Sources

- [Kubernetes documentation: Controllers](https://kubernetes.io/docs/concepts/architecture/controller/) — Current primary documentation checked December 8, 2026. Defines controllers as control loops that move current state toward desired state and report current state back through the API.; checked 2026-12-08.
- [Kubernetes documentation: Objects in Kubernetes](https://kubernetes.io/docs/concepts/overview/working-with-objects/) — Current primary documentation checked December 8, 2026. Describes persistent objects as records of intent and separates desired <code>spec</code> from observed <code>status</code>.; checked 2026-12-08.
- [Kubernetes Blog: How the controller-runtime cache actually works](https://kubernetes.io/blog/2026/07/29/controller-runtime-cache-explained/) — Recent primary engineering deep dive published July 29, 2026; checked December 8, 2026. Explains eventual cache consistency, keyed work queues, and why reconciliation must read current state and be idempotent. It is implementation guidance, not an API guarantee.; checked 2026-12-08.
- [Amazon EKS documentation: ACK concepts](https://docs.aws.amazon.com/eks/latest/userguide/ack-concepts.html) — Current official AWS documentation checked December 8, 2026. Shows a production application of reconciliation: compare Kubernetes intent with actual AWS resources, apply deltas, update status conditions, and periodically detect drift.; checked 2026-12-08.
