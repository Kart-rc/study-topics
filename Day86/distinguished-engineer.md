# If recovery must create capacity, the control plane is still in your blast radius

Distinguished Engineer · Day86 · 15 minutes

Audit a recovery path for control-plane work, then decide when pre-provisioned capacity and bounded degradation are required to meet the recovery objective.

## Recall (2 minutes)

<p><a href="../Day44/distinguished-engineer.html">Day44: Page for action now; ticket work that can wait</a></p><p>Users are healthy but CPU is 85%. What is the default route?</p><details><summary>Recall first, then reveal the refresher</summary><p>Track and investigate without paging. A cause metric is useful evidence but not automatically an urgent user symptom.</p></details><p><a href="../Day49/distinguished-engineer.html">Day49: Put things that change together behind one ownership boundary</a></p><p>Price and promotion change together in five of six releases. What does that suggest?</p><details><summary>Recall first, then reveal the refresher</summary><p>Test whether they belong in one cohesive capability boundary. Repeated co-change is evidence that the current boundary cuts through one unit of work.</p></details>

## Understand (4 minutes)

An emergency exit is not independent if the receptionist must create a new badge while the building is on fire. The door may be healthy, but the recovery path still depends on the system that issues access. Cloud recovery has the same trap: a runbook says “fail over,” but its first steps create instances, nodes, routes, roles, or storage.

A control plane changes the system: create, update, delete, scale, or describe resources. A data plane does the ordinary useful work with resources that already exist. AWS calls a design statically stable when it can keep operating through an impairment without needing dynamic changes from an impaired dependency. That can mean pre-provisioning enough capacity, retaining last-known configuration, starting independently, or queuing bounded updates asynchronously.

Static does not mean “nothing ever changes,” and it does not mean every workload must run active-active. It means the failure state is prepared before the failure. The capacity, routes, roles, configuration, and operator path required by the recovery objective already exist and have been rehearsed. The tradeoff is standing cost and operational complexity. The bound also matters: pre-provisioned capacity that handles normal demand after one zone fails may still overload during a simultaneous demand surge.

Foundation. The 2019 Amazon Builders' Library article explains static stability using Availability Zones. Current guidance. AWS Well-Architected REL11-BP04 says to minimize control-plane operations during recovery, while REL13-BP02 ties the standing recovery state to explicit RTO, RPO, and cost choices. Architecture claim. A Distinguished Engineer should make every recovery action visible, classify it as data plane or control plane, and reserve only the standing capacity justified by the business objective. This lesson makes no new product-release claim.



A synthetic multi-AZ data platform needs 80 execution slots. Its inexpensive normal layout is A=40, B=20, C=20. All 80 slots serve demand while every zone is healthy.

Zone A then fails. The runbook plans to launch 40 new slots in B and C, but the compute control plane is unavailable during the incident. Only the 40 existing slots remain, so 40 units of work are unserved. Automation did not remove the dependency; it only called the dependency faster.

A statically stable layout pre-provisions A=40, B=40, C=40. It costs 50% more standing capacity than the 80-slot baseline, but after losing A, B and C already provide 80 slots. No capacity-creation action is needed. If demand simultaneously rises to 105, the design still serves only 80 and sheds or defers 25. That is the explicit bound: one-zone loss at normal demand, not unlimited recovery.



## Read the visual

The visual keeps the same 105-slot scale across all four states. The first view shows 80 existing slots serving 80 demand. The failure view removes A's 40 slots and draws the blocked control-plane launch, leaving only 40 served. The static view starts with larger B and C boxes, so their 80 slots already exist when A fails. The final view keeps that same 80 capacity but extends demand to 105, exposing the 25-slot bound instead of implying unlimited resilience.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this analysis when a recovery objective assumes fast failover but the runbook launches EKS nodes, creates EMR capacity, changes Route 53 records, provisions storage, or fetches configuration from the impaired location.

**Practical example.** For an hourly Spark estate, reserve enough warm worker capacity for tier-1 pipelines after one-zone loss, pre-create IAM roles and queues, and defer lower-tier backfills. For Kubernetes, adding pods to existing over-provisioned nodes avoids the stronger dependency on adding nodes during the incident.

**How to decide.** List every action from detection to restored service. Mark each create/update/delete/scale/describe step as a control-plane dependency. If the promised RTO cannot tolerate that dependency, pre-provision or choose a data-plane switch. Size the standing state to a named failure and demand envelope, then load-shed outside the bound.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
demand=80; dynamic={'A':40,'B':20,'C':20}; normal={'existing_capacity':sum(dynamic.values()),'served':min(demand,sum(dynamic.values())),'shortfall':max(0,demand-sum(dynamic.values())),'control_plane_actions':0}
dynamic_after_failure={'A':0,'B':20,'C':20}; control_plane='unavailable'; coupled={'existing_capacity':sum(dynamic_after_failure.values()),'needed_launch':40,'served':sum(dynamic_after_failure.values()),'shortfall':demand-sum(dynamic_after_failure.values()),'control_plane_actions_blocked':1}
preprovisioned={'A':40,'B':40,'C':40}; static_after_failure={'A':0,'B':40,'C':40}; static_recovery={'standing_capacity':sum(preprovisioned.values()),'remaining_capacity':sum(static_after_failure.values()),'served':min(demand,sum(static_after_failure.values())),'shortfall':max(0,demand-sum(static_after_failure.values())),'control_plane_actions':0,'standing_overhead_pct':50}
surge_demand=105; bounded={'served':min(surge_demand,static_recovery['remaining_capacity']),'shortfall':max(0,surge_demand-static_recovery['remaining_capacity']),'action':'shed_or_delay_tier_2'}; decision={'normal':normal,'coupled':coupled,'static_recovery':static_recovery,'surge_boundary':bounded,'rule':'prepare the failure state before failure'}
```

1. The cheap 40/20/20 layout has exactly 80 existing slots and serves normal demand.

   Changed values: `{"demand": 80, "dynamic": {"A": 40, "B": 20, "C": 20}, "normal": {"existing_capacity": 80, "served": 80, "shortfall": 0, "control_plane_actions": 0}}`

2. After A fails, only 40 slots remain; the planned launch of 40 is blocked with the control plane.

   Changed values: `{"dynamic_after_failure": {"A": 0, "B": 20, "C": 20}, "control_plane": "unavailable", "coupled": {"existing_capacity": 40, "needed_launch": 40, "served": 40, "shortfall": 40, "control_plane_actions_blocked": 1}}`

3. Pre-provisioning raises standing capacity to 120; after one-zone loss, 80 existing slots serve all normal demand.

   Changed values: `{"preprovisioned": {"A": 40, "B": 40, "C": 40}, "static_after_failure": {"A": 0, "B": 40, "C": 40}, "static_recovery": {"standing_capacity": 120, "remaining_capacity": 80, "served": 80, "shortfall": 0, "control_plane_actions": 0, "standing_overhead_pct": 50}}`

4. A 105-slot surge exceeds the stated bound by 25, so the design needs explicit degradation or more standing capacity.

   Changed values: `{"surge_demand": 105, "bounded": {"served": 80, "shortfall": 25, "action": "shed_or_delay_tier_2"}, "decision": {"normal": {"existing_capacity": 80, "served": 80, "shortfall": 0, "control_plane_actions": 0}, "coupled": {"existing_capacity": 40, "needed_launch": 40, "served": 40, "shortfall": 40, "control_plane_actions_blocked": 1}, "static_recovery": {"standing_capacity": 120, "remaining_capacity": 80, "served": 80, "shortfall": 0, "control_plane_actions": 0, "standing_overhead_pct": 50}, "surge_boundary": {"served": 80, "shortfall": 25, "action": "shed_or_delay_tier_2"}, "rule": "prepare the failure state before failure"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs deterministic slot arithmetic over one authored scenario. It proves the displayed values, not real AWS availability, failover success, or a universal capacity recommendation.

## Explore (remaining exploration time)

Move from the cheap normal layout to a failed dynamic recovery, then to pre-provisioned recovery and an overload boundary. Predict served demand and control-plane actions before revealing each state.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed zone capacities as the executed Python replay. It does not call AWS, EKS, EMR, Route 53, or ARC and does not model provisioning latency, quotas, data replication, scheduler behavior, credential expiry, correlated failures, or cost beyond a simple slot count. A whole-zone loss and an unavailable capacity control plane are authored assumptions. Pre-provisioning compute alone does not make data, routes, identity, configuration, monitoring, operator access, or failback statically stable. The 50% overhead is specific to this 40/20/20 example, not a universal recommendation.

## Quiz (4 minutes)

1. Zone A fails in the 40/20/20 layout while the capacity control plane is unavailable. What can the existing B and C capacity serve?
   - 40 of 80 demand, leaving a shortfall of 40
   - All 80 because Auto Scaling is configured
   - Zero because every data-plane action stops

2. Why does the 40/40/40 layout improve this recovery path?
   - After losing one zone, 80 slots already exist and no capacity-creation action is required
   - It guarantees protection from every correlated failure
   - It removes the need to replicate data and configuration

3. Demand rises to 105 after one zone fails in the statically stable layout. What is the correct conclusion?
   - The design is bounded at 80 remaining slots, so 25 must be shed, delayed, or covered by a stronger design
   - Static stability automatically creates the missing 25
   - The recovery objective is met because the control plane was not called

4. Take one recovery runbook and label every action as data plane or control plane. Which control-plane action is most likely to break the promised RTO, and what could exist before the incident instead?
5. Define a recovery capacity envelope for one tier-1 data workload: failure assumed, normal demand, surge demand, standing capacity, work to shed, and the business reason the added cost is justified.

<details><summary>Answer key — attempt first</summary>

1. 40 of 80 demand, leaving a shortfall of 40. B and C already contain 20 slots each. Automation that launches 40 more still depends on the unavailable control plane.

2. After losing one zone, 80 slots already exist and no capacity-creation action is required. The design prepares the named one-zone failure state in advance. Other dependencies and failure classes still need separate treatment.

3. The design is bounded at 80 remaining slots, so 25 must be shed, delayed, or covered by a stronger design. Avoiding the control plane does not create infinite capacity. State the demand envelope and degradation rule alongside the recovery promise.

</details>

## Sources

- [Amazon Builders' Library: Static stability using Availability Zones](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones) — AWS primary engineering article published December 5, 2019 and checked December 19, 2026. It defines static stability and explains pre-provisioning for zonal impairment.; checked 2026-12-19.
- [AWS Well-Architected REL11-BP04: Rely on the data plane and not the control plane during recovery](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_withstand_component_failures_avoid_control_plane.html) — Current AWS primary guidance checked December 19, 2026. It identifies control-plane recovery anti-patterns and recommends pre-scaled resources or data-plane switches.; checked 2026-12-19.
- [AWS Fault Isolation Boundaries: Static stability](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/static-stability.html) — Current AWS primary whitepaper guidance checked December 19, 2026. It covers independent startup, pre-provisioning, retained state, and bounded asynchronous interaction.; checked 2026-12-19.
- [AWS Well-Architected REL13-BP02: Use defined recovery strategies](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp02.html) — Current AWS primary guidance checked December 19, 2026. It links standing recovery state and pre-reserved capacity to RTO, RPO, cost, and tested failover/failback plans.; checked 2026-12-19.
