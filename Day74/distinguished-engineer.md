# Choose useful work before overload chooses randomly

Distinguished Engineer · Day74 · 15 minutes

Design admission control that protects critical work, preserves recovery headroom, and prevents retries from turning an overload into a self-sustaining failure.

## Recall (2 minutes)

<p><a href="../Day39/distinguished-engineer.html">Day39: A game day needs a measurable hypothesis and a stop condition</a></p><p>Success falls to 97.8% and the stop threshold is 98%. What next?</p><details><summary>Recall first, then reveal the refresher</summary><p>Terminate the fault and restore the system. A stop condition is a guardrail, not a suggestion.</p></details><p><a href="../Day43/distinguished-engineer.html">Day43: Steer common work, block catastrophic work, and recover the rest</a></p><p>A public bucket is always forbidden and machine-detectable. Best primary control?</p><details><summary>Recall first, then reveal the refresher</summary><p>A hard guardrail. A deterministic catastrophic condition should be blocked before it crosses the boundary.</p></details>

## Understand (4 minutes)

Imagine an elevator rated for ten people. Letting twenty people squeeze in is not fairness: the elevator stalls and nobody arrives. A door attendant who admits ten people keeps useful movement going. A good attendant does one more thing—during an emergency, they reserve space for firefighters instead of filling every slot with ordinary trips.

A service behaves the same way. Once offered work exceeds tested capacity, an unbounded queue converts excess demand into latency. Clients time out, retry, and add still more demand. Admission control is a product decision expressed as a control loop: decide which work matters now, reject or defer excess work before it consumes scarce resources, and leave enough headroom for health checks, completion calls, failover, and recovery. A single flat throttle is safer than collapse, but it can still reject recovery traffic at random. Criticality-aware admission protects the work that keeps the platform alive.

Foundation. AWS describes load shedding as rejecting excess requests so accepted work retains low latency and goodput. Google SRE describes standardized criticality classes and earlier rejection of lower-criticality work under load. Current operational evidence. GitHub reported in March 2026 that rapid load growth, architectural coupling, and inadequate load-shedding safeguards contributed to broad availability incidents. That report is a vendor incident statement, not proof that one admission algorithm fits every platform.



A synthetic data-platform control API can safely complete 80 requests per second. Monday recovery brings 30 critical checkpoint repairs, 40 standard scheduled runs, and 50 deferrable backfills each second: 120 offered requests.

With no gate, the queue grows by 40 requests each second. After ten seconds it holds 400 requests—five seconds of work even if arrivals stop. A flat 80-request throttle keeps the queue at zero, but in this fixed example it rejects 10 critical repairs along with ordinary work. Priority admission accepts all 30 critical and 40 standard requests plus 10 backfills, yet leaves no recovery margin. The final policy targets 70 requests: it accepts 30 critical, 35 standard, and 5 backfills; defers 50; preserves 10 requests per second of headroom; and permits only two controlled retries per second.

The last design deliberately sacrifices optional throughput. Its success criterion is not “accept everything”; it is “keep the most valuable work useful while the system is impaired.”



## Read the visual

The lab holds arrivals and capacity fixed while changing only admission policy. The first state highlights queue growth; the flat state shows critical work being rejected; the priority state protects critical work but exposes zero headroom; the guarded state makes the intentional trade visible—50 deferred requests buy 10 units of recovery margin and a two-per-second retry budget.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use admission-control design when an API, Kafka consumer gateway, Spark job controller, metadata service, or model-serving endpoint can receive more concurrent or queued work than its tested bottleneck can finish within client deadlines.

**Practical example.** A shared AWS data platform must keep checkpoint repair, schema safety checks, and incident controls available while scheduled transformations and replayable backfills compete for the same catalog and database capacity.

**How to decide.** Measure the actual limiting resource, define a small cross-service criticality vocabulary, shed before expensive work, reserve tested recovery headroom, bound queues by age and size, and give clients explicit retry guidance with budgets and jitter. Audit who was admitted and rejected; a policy that cannot explain its choices is an outage risk.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
arrivals={'critical':30,'standard':40,'batch':50}; capacity=80; offered=sum(arrivals.values()); queue_after_10s=max(0,offered-capacity)*10; drain_delay_s=queue_after_10s/capacity
flat_admitted={'critical':20,'standard':27,'batch':33}; flat_rejected={k:arrivals[k]-flat_admitted[k] for k in arrivals}; flat_total=sum(flat_admitted.values())
priority_admitted={'critical':30,'standard':40,'batch':10}; priority_deferred={k:arrivals[k]-priority_admitted[k] for k in arrivals}; priority_headroom=capacity-sum(priority_admitted.values())
target=70; guarded_admitted={'critical':30,'standard':35,'batch':5}; guarded_deferred={k:arrivals[k]-guarded_admitted[k] for k in arrivals}; retry_budget_per_s=2; decision={'target_rps':target,'admitted':guarded_admitted,'deferred_per_s':sum(guarded_deferred.values()),'headroom_rps':capacity-target,'retry_budget_per_s':retry_budget_per_s}
```

1. Accepting every arrival grows the queue by 40 per second. After ten seconds, 400 queued requests represent five seconds of drain time.

   Changed values: `{"arrivals": {"critical": 30, "standard": 40, "batch": 50}, "capacity": 80, "offered": 120, "queue_after_10s": 400, "drain_delay_s": 5.0}`

2. The fixed flat allocation admits exactly 80 requests, but rejects ten critical repairs because the gate is value-blind.

   Changed values: `{"flat_admitted": {"critical": 20, "standard": 27, "batch": 33}, "flat_rejected": {"critical": 10, "standard": 13, "batch": 17}, "flat_total": 80}`

3. Criticality-aware admission protects recovery work and sheds batch, but consuming all 80 units leaves zero headroom.

   Changed values: `{"priority_admitted": {"critical": 30, "standard": 40, "batch": 10}, "priority_deferred": {"critical": 0, "standard": 0, "batch": 40}, "priority_headroom": 0}`

4. The guarded policy admits useful work, defers 50 requests per second, preserves 10 requests per second of headroom, and caps retries at two per second.

   Changed values: `{"target": 70, "guarded_admitted": {"critical": 30, "standard": 35, "batch": 5}, "guarded_deferred": {"critical": 0, "standard": 5, "batch": 45}, "retry_budget_per_s": 2, "decision": {"target_rps": 70, "admitted": {"critical": 30, "standard": 35, "batch": 5}, "deferred_per_s": 50, "headroom_rps": 10, "retry_budget_per_s": 2}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace computes deterministic arithmetic for one synthetic bottleneck. It does not generate traffic, model queueing distributions, exercise AWS services, or validate a production criticality policy.

## Explore (remaining exploration time)

Move through four overload policies. Before revealing each state, predict queue growth, which class loses work, and whether the platform still has capacity to recover.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed rates used in the executed Python replay. It is not AWS API Gateway, a production queue, a GitHub control, or a capacity benchmark. It assumes constant one-unit request cost and deterministic arrivals; it ignores burst distributions, concurrency, service-time variance, dependency-specific limits, fairness within a class, multi-region routing, cancellation cost, and malicious clients. Real admission should use measured resource signals rather than requests per second alone, because requests can have very different costs.

## Quiz (4 minutes)

1. A service can complete 80 requests per second but receives 120. Without admission control, how large is the queue after ten seconds?
   - 400 requests
   - 80 requests
   - 1,200 requests

2. Why is a flat 80-request throttle insufficient for a shared control plane?
   - It can reject recovery work without considering business or operational criticality
   - It always creates an unbounded queue
   - It makes request costs identical

3. What is the strongest reason to target 70 rather than the measured capacity of 80?
   - Preserve tested headroom for variance, health, and recovery while bounding retries
   - Make the dashboard show lower utilization
   - Guarantee that all batch work completes immediately

4. Choose one overloaded path in your platform. Name its real limiting resource, the signal that estimates saturation, three criticality classes, and the work you would reject before it consumes that resource.
5. Write an overload contract for one client: response code or error, Retry-After or no-retry guidance, retry budget, jitter, queue-age limit, audit fields, and the recovery-headroom test you would run.

<details><summary>Answer key — attempt first</summary>

1. 400 requests. The backlog grows by 120 − 80 = 40 requests each second; after ten seconds it holds 400.

2. It can reject recovery work without considering business or operational criticality. A flat cap stabilizes volume, but value-blind rejection can remove the very operations needed to restore service.

3. Preserve tested headroom for variance, health, and recovery while bounding retries. Capacity is not a goal to fill during impairment. Headroom is part of the recovery mechanism.

</details>

## Sources

- [AWS Builder Center: Using load shedding to avoid overload](https://builder.aws.com/content/3Eun1EEyX6p2e3VYNyRLSJzLuMV/using-load-shedding-to-avoid-overload) — Primary engineering foundation published and last modified December 5, 2019; checked December 7, 2026. Explains goodput, rejecting excess work before client timeouts, prioritizing requests, bounded queues, headroom, and the need to test far beyond breakage.; checked 2026-12-07.
- [Google SRE Book: Handling Overload](https://sre.google/sre-book/handling-overload/) — Primary SRE guidance checked December 7, 2026. Describes standardized criticality classes, per-customer limits, utilization-based rejection, bounded retries, and rejecting lower-criticality work earlier under overload.; checked 2026-12-07.
- [AWS Well-Architected: Design interactions to mitigate or withstand failures](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05.html) — Current official guidance checked December 7, 2026. Covers throttling above tested capacity, bounded retries with backoff and jitter, failing fast, limiting queues, and pre-tested emergency levers for non-critical load.; checked 2026-12-07.
- [GitHub: Addressing GitHub’s recent availability issues](https://github.blog/news-insights/addressing-githubs-recent-availability-issues-2/) — Recent primary incident report published March 11, 2026; checked December 7, 2026. GitHub attributes instability partly to rapid load growth, coupling, and inadequate safeguards for load shedding and throttling; this is incident evidence, not a universal design prescription.; checked 2026-12-07.
