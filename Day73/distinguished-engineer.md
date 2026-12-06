# Serialize the invariant—not the whole system

Distinguished Engineer · Day73 · 15 minutes

Shrink coordination to the smallest state that must agree, while preserving an explicit path for rare cross-key invariants.

## Recall (2 minutes)

<p><a href="../Day16/distinguished-engineer.html">Day16: Green before failure, red after: capacity for one-zone loss</a></p><p>At 120 requests/s and 60 capacity per AZ, what happens after one AZ is lost?</p><details><summary>Recall first, then reveal the refresher</summary><p>Each survivor reaches 100%. Two survivors each receive 60 requests/s, exactly their hard capacity.</p></details><p><a href="../Day32/distinguished-engineer.html">Day32: Put toil on a budget before it owns the roadmap</a></p><p>What makes manual onboarding likely toil?</p><details><summary>Recall first, then reveal the refresher</summary><p>It repeats, is automatable, and scales with tenants. Toil is classified by work characteristics, not taste.</p></details>

## Understand (4 minutes)

Imagine a library where one librarian must finish every checkout before the next patron anywhere in the building can borrow a book. The rule prevents two people taking the same copy, but it also makes unrelated shelves wait. The real invariant belongs to each copy, not the entire library.

Distributed control planes make the same mistake when they use one global lock because it is easy to reason about. Correctness may be strong, but one slow replica or hot tenant queues unrelated work. The design question is: which state must be ordered together? If the invariant is per dataset, branch, account, or shard, coordinate at that boundary. If two keys genuinely share an invariant, give that operation an explicit multi-key path rather than silently widening every write back to a global lock.

New development. GitHub reported in November 2026 that its new Git storage design stores immutable Git objects independently and orders reference updates with a Reference Compare-and-Swap service. GitHub says internal testing supported 5,000 concurrent agents and 7,200 pushes per second to one repository. Those are vendor-reported preview results, not a general benchmark for data catalogs or your platform.



A synthetic data-contract control plane receives eight writes across four products: three for orders, two for customers, two for fraud, and one for pricing. Each replicated compare-and-swap takes 25 ms. A catalog-wide lock takes 200 ms because all eight writes queue. Two coarse segments reduce the makespan to 125 ms, but unrelated products still collide.

Per-product compare-and-swap lets independent products progress together; only the three orders writes queue, so the makespan falls to 75 ms. But speed is not the whole answer. A customer-deletion contract and fraud-retention contract share a compliance invariant. Treating them as unrelated could expose a half-applied policy. The final design keeps per-product ordering as the default and uses one explicit joint transaction for that pair—small coordination for the rare invariant, not a global lock for every write.



## Read the visual

The queue lanes keep the same eight writes and 25 ms operation cost while only coordination scope changes. The global queue makes false contention visible; per-product lanes expose the hot key; the amber joint slot shows exactly where a cross-product invariant earns extra coordination without slowing every other write.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use coordination-scope analysis when a metadata catalog, schema registry, deployment controller, workflow scheduler, or agent commit service becomes slow because one lock or leader serializes unrelated tenants or keys.

**Practical example.** An enterprise control plane updates Delta table contracts, Kafka subject versions, and Snowflake sharing policies. Most updates are independent by data product; a few compliance operations span two products and need an explicit joint fence.

**How to decide.** Write the invariant first. Use per-key compare-and-swap when keys are independent, keep immutable payloads outside the serialized metadata path, and route true multi-key changes through a bounded transaction or workflow. Measure hot-key skew and conflict retries before claiming linear scale.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
writes=['orders','customers','fraud','orders','pricing','customers','orders','fraud']; rtt_ms=25; global_finish_ms=len(writes)*rtt_ms; global_blocked=len(writes)-1
segments={'A':['orders','fraud'],'B':['customers','pricing']}; segment_counts={s:sum(w in keys for w in writes) for s,keys in segments.items()}; segment_finish_ms=max(segment_counts.values())*rtt_ms
from collections import Counter
per_key=Counter(writes); per_key_finish_ms=max(per_key.values())*rtt_ms; cross_key_safe=False
joint_fence={'keys':['customers','fraud'],'operation':'delete-retention-policy','atomic':True}; decision={'default':'per-product CAS','exception':'explicit joint fence','makespan_ms':75,'cross_key_safe':True}
```

1. A catalog-wide lock schedules all eight writes on one lane, so unrelated work waits 200 ms for the slowest queue.

   Changed values: `{"writes": ["orders", "customers", "fraud", "orders", "pricing", "customers", "orders", "fraud"], "rtt_ms": 25, "global_finish_ms": 200, "global_blocked": 7}`

2. Two segments allow two lanes, but orders and fraud still collide in a five-write queue.

   Changed values: `{"segments": {"A": ["orders", "fraud"], "B": ["customers", "pricing"]}, "segment_counts": {"A": 5, "B": 3}, "segment_finish_ms": 125}`

3. Per-product compare-and-swap reduces the makespan to the hottest key: three orders writes, or 75 ms.

   Changed values: `{"per_key": {"orders": 3, "customers": 2, "fraud": 2, "pricing": 1}, "per_key_finish_ms": 75, "cross_key_safe": false}`

4. Add a bounded joint path for the one compliance invariant without widening every write back to the catalog lock.

   Changed values: `{"joint_fence": {"keys": ["customers", "fraud"], "operation": "delete-retention-policy", "atomic": true}, "decision": {"default": "per-product CAS", "exception": "explicit joint fence", "makespan_ms": 75, "cross_key_safe": true}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace computes a deterministic queue model. It does not run consensus, issue catalog writes, measure network latency, or prove correctness under failures.

## Explore (remaining exploration time)

Move through four scheduling designs. Before revealing each one, predict which writes block, the makespan, and whether the customer-deletion/fraud-retention invariant can be half-applied.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed eight-write schedule used in the executed Python replay. It is not GitHub Ref-CAS, a catalog benchmark, or a distributed consensus implementation. It ignores network variance, quorum failures, retries, starvation, replica recovery, clock uncertainty, hot-key bursts, storage costs, and multi-region failover. Per-key ordering improves concurrency only when work is spread across keys; a single hot key remains serialized, and cross-key invariants still need an explicit correctness mechanism.

## Quiz (4 minutes)

1. Eight writes touch four independent products, but one catalog lock serializes all of them. What should you identify before changing the lock?
   - The exact invariant and smallest state that must be ordered together
   - The fastest database available
   - A way to remove all consistency checks

2. Why can two hash segments still create avoidable waiting?
   - Unrelated keys that hash to the same segment share a queue
   - Segments eliminate replication
   - Every read must acquire both segment locks

3. Per-product CAS makes the schedule fast, but customer deletion and fraud retention must change together. What is the right boundary?
   - Keep per-product ordering for normal writes and use an explicit joint mechanism for that invariant
   - Restore the global lock for every catalog write
   - Accept half-applied compliance state because it is rare

4. Pick one shared control-plane lock in your platform. State the invariant it protects, the smallest safe key, the hottest-key risk, and one metric that would reveal false contention.
5. Name one operation that truly spans two keys. Design its explicit coordination path, failure recovery, and audit evidence without reintroducing a global lock for normal writes.

<details><summary>Answer key — attempt first</summary>

1. The exact invariant and smallest state that must be ordered together. Concurrency is safe only after the invariant boundary is explicit. The goal is smaller coordination, not weaker correctness.

2. Unrelated keys that hash to the same segment share a queue. Coarse partitioning raises throughput but preserves false contention within each segment.

3. Keep per-product ordering for normal writes and use an explicit joint mechanism for that invariant. The exceptional operation should pay the coordination cost. Unrelated writes should not inherit it.

</details>

## Sources

- [GitHub Engineering: Inside GitHub’s new Git storage architecture](https://github.blog/engineering/architecture-optimization/inside-githubs-new-git-storage-architecture/) — Recent primary engineering case; published November 5, 2026. Describes immutable object storage, Reference Compare-and-Swap, independently ordered references, disposable virtual replicas, and vendor-reported internal scale tests. Limited private preview results are contextual, not universal.; checked 2026-12-06.
- [GitHub Engineering: The bridge to agent-scale Git infrastructure](https://github.blog/engineering/architecture-optimization/the-bridge-to-agent-scale-git-infrastructure/) — Recent primary migration case; published October 21, 2026. Explains why repository-wide serialization made the slowest healthy replica bound every write and reports 3–4× higher throughput for different-reference writes in internal realistic tests.; checked 2026-12-06.
- [AWS Well-Architected: Use bulkhead architectures to limit scope of impact](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel10-bp03.html) — Current official architecture guidance checked December 6, 2026. Recommends independent bounded cells so shared-component failure does not spread across the workload; used here as a broader fault-isolation foundation.; checked 2026-12-06.
