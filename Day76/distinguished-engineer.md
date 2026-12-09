# One field, one authority—stop healthy controllers from fighting

Distinguished Engineer · Day76 · 15 minutes

Assign one authoritative writer to each mutable field, detect ownership conflicts, and transfer authority explicitly so individually healthy control loops do not create a system-level outage.

## Recall (2 minutes)

<p><a href="../Day33/distinguished-engineer.html">Day33: A shared quota is a shared failure domain</a></p><p>Finance stays at 350 while ML rises to 750 under a 1,000 quota. What happens?</p><details><summary>Recall first, then reveal the refresher</summary><p>Combined demand exceeds the shared ceiling by 100. Shared limits couple otherwise unrelated demand.</p></details><p><a href="../Day40/distinguished-engineer.html">Day40: When overloaded, finish valuable work before starting expendable work</a></p><p>Capacity is 100; checkout demand is 80 and crawler demand is 50. Priority admission completes what?</p><details><summary>Recall first, then reveal the refresher</summary><p>80 checkout and 20 crawler units. Finish the higher-priority 80, then use the remaining 20.</p></details>

## Understand (4 minutes)

Imagine two thermostats wired to one heater. One is set to 68°F and the other to 72°F. Each sensor is accurate and each controller follows its rule, yet the heater keeps switching because both controllers believe the same output belongs to them. The failure is not a bad algorithm. It is ambiguous authority.

Control planes have the same problem. A GitOps reconciler can continuously restore spec.replicas = 3 while an autoscaler continuously writes 5 for current demand. Every local decision is defensible. Together they create churn. The architectural rule is narrower than “one controller per object”: one authoritative writer per mutable field or invariant. Controllers may safely share an object when their fields are disjoint and ownership is explicit.

Foundation. Kubernetes controllers manage particular aspects of state, and Server-Side Apply records which field manager owns which fields. A competing apply is rejected as a conflict unless ownership is forced. Current operational guidance. Kubernetes warns that a manifest which keeps spec.replicas while an HPA is active can reset the replica count and cause thrashing. Architecture claim. Treat field authority, conflict policy, and ownership transfer as part of the control-plane contract—not as an implementation detail discovered during an incident.



A synthetic Kafka replay service runs on EKS. GitOps owns the workload manifest and applies three replicas. During a backlog, the HPA calculates five replicas. HPA writes 5; GitOps observes drift and restores 3; HPA sees demand and returns to 5. The workers repeatedly join and leave the Kafka consumer group, creating rebalances and cold starts even though both controllers are healthy.

A field-level contract fixes the system. GitOps owns the image, resource requests, and HPA policy (minReplicas = 3, maxReplicas = 5, metric target). HPA alone owns the live replica count through the scale interface. The continuously applied workload manifest omits spec.replicas, or ownership is transferred deliberately. Under the same demand, the system changes once from three to five and stays there.

Server-Side Apply can turn an accidental overwrite into a visible conflict, but a conflict is a signal, not a complete fix. Blindly forcing the write only transfers ownership and may hide the design error.



## Read the visual

The visual holds demand at five while changing the authority model. In the fight, replicas move 3 → 5 → 3 → 5 and both writers claim the same field. Conflict detection freezes the overwrite and exposes the owner, but leaves demand unmet. With a field contract, GitOps owns policy, HPA owns live scale, replicas change once from three to five, and then remain stable.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use field-level authority contracts whenever multiple control loops touch the same resource: GitOps plus autoscaling, an operator plus a platform policy controller, schema automation plus manual governance, or a data-product controller plus cloud IAM automation.

**Practical example.** For a replay-worker Deployment, the platform team owns image and autoscaling policy while HPA owns the live scale. Kafka lag drives demand, but GitOps does not overwrite the HPA result on every sync.

**How to decide.** Inventory every mutable field, name its authoritative workflow, choose conflict behavior, and define an explicit transfer procedure. Prefer detectable conflicts over silent last-writer-wins. Do not force ownership until the previous owner has stopped managing that field and the handoff is intentional.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
replicas=3; gitops_claim={'replicas':3}; hpa_claim={'replicas':5}; timeline=[('gitops',replicas)]
replicas=hpa_claim['replicas']; timeline.append(('hpa',replicas)); replicas=gitops_claim['replicas']; timeline.append(('gitops',replicas)); replicas=hpa_claim['replicas']; timeline.append(('hpa',replicas)); mutations=sum(timeline[i][1]!=timeline[i-1][1] for i in range(1,len(timeline)))
conflict={'manager':'hpa','field':'spec.replicas','owner':'gitops','write':'rejected'}
contract={'gitops_owns':['image','resources','hpa.min','hpa.max'],'hpa_owns':['scale.replicas']}; replicas=min(max(5,3),5); decision={'replicas':replicas,'mutations_after_contract':1,'conflicts':0,'principle':'one authoritative writer per field'}
```

1. Demand is initially hidden behind the GitOps value of three. Both writers have a claim, but their disagreement has not yet executed.

   Changed values: `{"replicas": 3, "gitops_claim": {"replicas": 3}, "hpa_claim": {"replicas": 5}, "timeline": [["gitops", 3]]}`

2. The live value changes 3 → 5 → 3 → 5. Three mutations represent worker churn and repeated consumer-group rebalance risk.

   Changed values: `{"replicas": 5, "timeline": [["gitops", 3], ["hpa", 5], ["gitops", 3], ["hpa", 5]], "mutations": 3}`

3. A Server-Side Apply-style conflict turns the ownership collision into an explicit signal. It prevents an overwrite but does not satisfy demand.

   Changed values: `{"conflict": {"manager": "hpa", "field": "spec.replicas", "owner": "gitops", "write": "rejected"}}`

4. After authority is partitioned, HPA makes one bounded scale decision and GitOps no longer restores the old count.

   Changed values: `{"contract": {"gitops_owns": ["image", "resources", "hpa.min", "hpa.max"], "hpa_owns": ["scale.replicas"]}, "decision": {"replicas": 5, "mutations_after_contract": 1, "conflicts": 0, "principle": "one authoritative writer per field"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace mutates one integer and records deterministic values. It does not run Kubernetes, Server-Side Apply, HPA, EKS, GitOps, or Kafka, and it does not prove correctness under concurrent API updates.

## Explore (remaining exploration time)

Step through a stable baseline, an ownership fight, a detected Server-Side Apply conflict, and a clean field contract. Predict the next replica value and consumer-group impact before revealing each state.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed values used in the executed Python replay. It is not Kubernetes, GitOps, HPA, EKS, or Kafka. HPA normally writes the scale subresource; the model compresses different API paths into one field-ownership story. Server-Side Apply conflict detection applies to Apply operations, while update and patch semantics differ. Real systems also include HPA stabilization windows, metric delay, pod readiness, rollout strategy, disruption budgets, API versions, stale caches, concurrent writes, and Kafka rebalance behavior. A single owner prevents this class of fight; it does not guarantee good scaling policy or availability.

## Quiz (4 minutes)

1. GitOps keeps writing 3 replicas while HPA keeps writing 5. What is the primary design defect?
   - Both workflows believe they own the same mutable field
   - The HPA target is necessarily too high
   - Kafka cannot run on Kubernetes

2. What is the cleanest field contract for this example?
   - GitOps owns image and autoscaling policy; HPA owns the live replica count
   - Both writers keep replicas and the fastest one wins
   - Disable conflict reporting and force every apply

3. Where does this model stop being sufficient?
   - It omits API-path differences, stabilization, metric lag, concurrency, rollout constraints, and real Kafka behavior
   - Whenever live replicas equal the desired replicas
   - Only when more than five replicas are needed

4. Choose one shared resource in your platform. List the controllers that touch it, assign one authoritative workflow to each mutable field, and name any field whose ownership is currently ambiguous.
5. Design an ownership handoff for one field. State how the old writer stops, how the new writer claims authority, which conflict is expected during the transition, and what evidence proves the handoff completed safely.

<details><summary>Answer key — attempt first</summary>

1. Both workflows believe they own the same mutable field. The loops can each be healthy locally. Ambiguous authority over the replica field creates the fight.

2. GitOps owns image and autoscaling policy; HPA owns the live replica count. Controllers can share an object safely when ownership is explicit and fields are disjoint.

3. It omits API-path differences, stabilization, metric lag, concurrency, rollout constraints, and real Kafka behavior. Field authority removes one failure mode; production scaling still requires correct policy and failure handling.

</details>

## Sources

- [Kubernetes documentation: Server-Side Apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) — Current primary documentation checked December 9, 2026. Defines field managers, managed fields, conflict detection, forced ownership transfer, and shared ownership when managers apply the same value.; checked 2026-12-09.
- [Kubernetes documentation: Horizontal Pod Autoscaling](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) — Current primary documentation checked December 9, 2026. Warns that leaving <code>spec.replicas</code> in a workload manifest while HPA is active can reset the scale during apply and cause thrashing or flapping.; checked 2026-12-09.
- [Kubernetes documentation: Controllers](https://kubernetes.io/docs/concepts/architecture/controller/) — Current primary documentation checked December 9, 2026. Describes controllers as control loops that manage particular aspects of cluster state and coordinate through API resources.; checked 2026-12-09.
- [Kubernetes Blog: Live and let live with Kluctl and Server Side Apply](https://kubernetes.io/blog/2022/11/04/live-and-let-live-with-kluctl-and-ssa/) — Primary Kubernetes engineering article originally published November 4, 2022, last modified January 3, 2026, and checked December 9, 2026. Recommends applying only relevant fields and using <code>managedFields</code> to investigate unexpected ownership claims.; checked 2026-12-09.
