# A green status must name the generation it actually observed

Distinguished Engineer · Day77 · 15 minutes

Treat status as evidence about a specific desired-state generation, so automation waits on stale green signals instead of releasing against intent the controller has not processed.

## Recall (2 minutes)

<p><a href="../Day44/distinguished-engineer.html">Day44: Page for action now; ticket work that can wait</a></p><p>Users are healthy but CPU is 85%. What is the default route?</p><details><summary>Recall first, then reveal the refresher</summary><p>Track and investigate without paging. A cause metric is useful evidence but not automatically an urgent user symptom.</p></details><p><a href="../Day46/distinguished-engineer.html">Day46: Scaling lead time spends headroom before new capacity arrives</a></p><p>Capacity is 1,000 rps, growth 70 rps/min, and lead time four minutes. What is the latest deterministic trigger?</p><details><summary>Recall first, then reveal the refresher</summary><p>720 rps. Reserve 70×4=280 rps of headroom: 1,000−280=720.</p></details>

## Understand (4 minutes)

Imagine a restaurant inspection card that says “passed,” but the card belongs to last year’s kitchen. The word is positive. The evidence is stale. Before trusting it, you need both the result and the version of the thing that was inspected.

Control-plane status has the same problem. A controller may have written Ready=True for generation 7. An operator then changes the desired specification, creating generation 8. Until the controller catches up, the old green condition can remain visible. A gate that reads only Ready can release work against intent that has never been observed.

The safe predicate is a pair: the condition is positive and its observedGeneration matches the object’s current metadata.generation. A mismatch means “stale,” not “failed” and not “ready.” Foundation. Kubernetes standard conditions define observedGeneration as the generation on which the condition was based. Current operational example. Gateway API calls the equality check a staleness-detection checksum. Recent platform evolution. Current Kubernetes documentation says Pod observed-generation tracking became stable in v1.35 after first appearing in v1.33. That version detail is an implementation development; the broader status-versioning rule applies only where an API actually exposes and correctly maintains the field.



A synthetic ReplayPool resource runs Kafka replay workers on EKS. At generation 7, the desired image is worker:v1. Three v1 workers are actually ready, and status says Ready=True, observedGeneration=7. Both a naive gate and a generation-aware gate may release traffic.

An operator changes the desired image to worker:v2. The API records generation 8 immediately, but the controller has not reconciled yet. Actual workers are still v1, and the old status still says Ready=True, observedGeneration=7. A naive gate reads the green word and releases. A safer gate compares 7 with 8 and returns WAIT_STALE.

After the controller rolls out v2 and verifies the workers, it writes Ready=True, observedGeneration=8. Only then does the generation-aware gate release. The generation number does not prove the controller’s work is correct; it proves that the reported condition at least refers to the current desired version.



## Read the visual

The visual answers whether a green condition is current. At generation 7, desired, actual, and observed generation agree. After the desired image changes to v2, metadata reaches generation 8 while actual workers and the Ready condition remain on generation 7; the boolean-only gate says GO, but the generation-aware gate says WAIT_STALE. Once actual workers become v2 and observedGeneration becomes 8, the strict gate changes to GO.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use generation-aware gates when one automation depends on status produced asynchronously by another: custom operators, GitOps promotion, data-product provisioning, schema rollout, access-policy reconciliation, or external cloud-resource controllers.

**Practical example.** A platform promotion job should not route a Kafka replay workload to worker:v2 merely because ReplayPool still shows Ready=True from worker:v1. It requires Ready=True for the current generation before releasing traffic.

**How to decide.** Define every machine-consumed condition as status plus freshness evidence. Compare current generation with observed generation, treat a mismatch as Unknown or waiting, and set a timeout for controller failure. Use a simpler boolean only when the API guarantees that the boolean cannot survive an intent change and documents that contract.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
pool={'generation':7,'desired_image':'worker:v1','actual_image':'worker:v1','ready':True,'observed_generation':7}; baseline_gate='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT'
pool['generation']=8; pool['desired_image']='worker:v2'; naive_after_update='GO' if pool['ready'] else 'WAIT'
guarded_before='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT_STALE'; generation_gap=pool['generation']-pool['observed_generation']
pool['actual_image']='worker:v2'; pool['observed_generation']=8; pool['ready']=True; guarded_after='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT'; decision={'generation':pool['generation'],'observed_generation':pool['observed_generation'],'naive_after_update':naive_after_update,'guarded_before':guarded_before,'guarded_after':guarded_after}
```

1. Generation 7 is both ready and observed. The release decision is based on current evidence.

   Changed values: `{"pool": {"generation": 7, "desired_image": "worker:v1", "actual_image": "worker:v1", "ready": true, "observed_generation": 7}, "baseline_gate": "GO"}`

2. The spec update increments generation to eight, but old status remains Ready for generation seven. A boolean-only gate incorrectly says GO.

   Changed values: `{"pool": {"generation": 8, "desired_image": "worker:v2", "actual_image": "worker:v1", "ready": true, "observed_generation": 7}, "naive_after_update": "GO"}`

3. The generation-aware gate sees a gap of one and blocks release without calling the rollout failed.

   Changed values: `{"guarded_before": "WAIT_STALE", "generation_gap": 1}`

4. After the controller processes generation eight and verifies v2, the fresh positive condition allows release.

   Changed values: `{"pool": {"generation": 8, "desired_image": "worker:v2", "actual_image": "worker:v2", "ready": true, "observed_generation": 8}, "guarded_after": "GO", "decision": {"generation": 8, "observed_generation": 8, "naive_after_update": "GO", "guarded_before": "WAIT_STALE", "guarded_after": "GO"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace mutates one dictionary and records deterministic values. It does not run Kubernetes, Gateway API, EKS, Kafka, or a controller, and it does not prove that a matching condition is truthful or sufficient for production release.

## Explore (remaining exploration time)

Step through a fresh green status, a specification update, a naive release, a generation-aware block, and final convergence. Predict the release decision before revealing each state.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed values used in the executed Python replay. It is not Kubernetes, Gateway API, EKS, Kafka, or a real controller. It assumes generation increases on the relevant spec update, one controller writes status, the controller reports observedGeneration honestly, and the consumer reads one coherent object snapshot. APIs differ: not every status field has observedGeneration, metadata-only changes may not increment generation, and resourceVersion serves different concurrency/freshness purposes. Equality prevents this stale-status mistake; it does not prove the rollout is safe, the health check is meaningful, or the external system is correct.

## Quiz (4 minutes)

1. ReplayPool is generation 8, but Ready=True has observedGeneration 7. What should a generation-aware release gate do?
   - Wait because the green condition is stale
   - Release because any True condition is current
   - Rewrite metadata.generation back to 7

2. Why require both Ready=True and observedGeneration == metadata.generation?
   - The boolean describes outcome while the equality identifies which desired version was evaluated
   - The equality proves every external side effect is correct
   - Generation replaces the need for a health condition

3. Where does this rule stop being sufficient?
   - When the controller reports misleading status, the health check is weak, the API lacks generation semantics, or external reality changes afterward
   - Whenever generation and observedGeneration are equal
   - Only when more than one worker exists

4. Choose one asynchronous status in your platform. Write the exact release predicate, including the desired version, observed version, positive condition, and timeout behavior.
5. Describe an incident in which a green status could outlive the intent it described. State what version evidence would expose the stale signal and what the consumer should do while waiting.

<details><summary>Answer key — attempt first</summary>

1. Wait because the green condition is stale. The condition may be positive, but it does not describe generation 8. A safe gate waits for current evidence.

2. The boolean describes outcome while the equality identifies which desired version was evaluated. Status and freshness answer different questions. Neither one is sufficient alone.

3. When the controller reports misleading status, the health check is weak, the API lacks generation semantics, or external reality changes afterward. A matching generation prevents stale evidence; it does not prove semantic correctness or continued health.

</details>

## Sources

- [Kubernetes API reference: Condition (meta/v1)](https://kubernetes.io/docs/reference/kubernetes-api/definitions/condition-v1-meta/) — Current primary documentation checked December 10, 2026. Defines observedGeneration as the metadata generation on which a condition was based and gives the stale 12-versus-9 example.; checked 2026-12-10.
- [Kubernetes documentation: Custom Resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) — Current primary documentation checked December 10, 2026. Describes declarative custom controllers, spec/status responsibility separation, and generation increments for custom-resource data changes when status is separated.; checked 2026-12-10.
- [Gateway API documentation: Troubleshooting and Status](https://gateway-api.sigs.k8s.io/docs/concepts/troubleshooting/) — Current official SIG documentation checked December 10, 2026. Requires checking condition observedGeneration against metadata.generation and describes the comparison as a staleness-detection checksum.; checked 2026-12-10.
- [Kubernetes documentation: Resize CPU and Memory Resources assigned to Containers](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/) — Current primary documentation checked December 10, 2026. Documents top-level Pod status.observedGeneration and says Pod observed-generation tracking is stable since Kubernetes v1.35 after first availability in v1.33.; checked 2026-12-10.
