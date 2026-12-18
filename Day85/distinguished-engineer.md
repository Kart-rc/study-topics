# Quota headroom is not isolation—one tenant can still spend it

Distinguished Engineer · Day85 · 15 minutes

Separate capacity headroom, per-tenant fairness, and fault isolation so a larger shared limit is never mistaken for a smaller blast radius.

## Recall (2 minutes)

<p><a href="../Day21/distinguished-engineer.html">Day21: An architecture rule that cannot fail the build is only advice</a></p><p>Build is green but PII is public. Senior response?</p><details><summary>Recall first, then reveal the refresher</summary><p>Add an executable pre-deploy rule at the boundary. The missing mechanism is enforcement, not awareness.</p></details><p><a href="../Day37/distinguished-engineer.html">Day37: Match decision process to reversal cost</a></p><p>A change is flag-protected and rolls back in five minutes for one team. Default process?</p><details><summary>Recall first, then reveal the refresher</summary><p>A local guarded experiment with evidence. Reversible choices should not inherit one-way-door ceremony.</p></details>

## Understand (4 minutes)

Increasing an apartment building's electrical service does not give every apartment its own breaker. One resident can still consume the shared supply. A bigger service entrance provides headroom; individual breakers enforce fairness; separate panels contain a larger class of faults. Platform limits work the same way.

An account, Region, cluster, or broker quota answers, “How much can this shared boundary consume?” Raising it delays exhaustion, but it does not reserve capacity for tenant B when tenant A surges. A per-tenant or per-client quota answers, “How much may this identity consume?” It can protect B from A's demand, yet both tenants may still share deployment, control-plane, account-limit, poison-pill, and state-corruption failure modes. A cell is a bounded, independently deployable failure domain. Cells contain more failure classes, but introduce placement, duplication, evacuation, and routing work.

Foundation. AWS Service Quotas defines account-, resource-, or Region-scoped maxima; Apache Kafka supports client quotas to prevent high-volume clients from monopolizing broker resources. Current architecture guidance. AWS Well-Architected recommends bounded, independent cells with minimal cross-cell interaction, monitored placement capacity, and enough unused capacity for failover. Architecture claim. A Distinguished Engineer should name the protected resource, the admitted identity, and the failure boundary separately. “We raised the quota” is a capacity statement, not an isolation argument.



A synthetic regional data platform has 100 shared execution slots. Tenant A asks for 85 and tenant B asks for 20. Under first-come allocation, A receives 85 and B receives 15, so B is short by 5.

The team raises the shared limit to 140. A then surges to 125 while B still asks for 20. A receives 125 and B again receives 15. The threshold moved, but the noisy-neighbor mechanism did not. Adding per-tenant budgets—70 for A and 30 for B—lets B receive all 20 slots. That fixes this fairness problem, but both tenants still occupy one cluster and account failure domain.

Finally, the team places each tenant in an independent bounded cell. When A's cell is impaired, B's healthy cell still serves 20 slots. The affected-tenant count falls from two to one for that modeled failure. The shared router remains a dependency, and cell B needs enough spare capacity only if the design promises to evacuate A into it.



## Read the visual

The first two views use one shared boundary and the same allocation mechanism: the limit grows from 100 to 140, but A's demand grows from 85 to 125 and B remains at 15 served. The third view draws tenant-budget boundaries inside the shared cluster: B is protected, yet the outer cluster/account boundary still surrounds both tenants. The fourth view draws two independently bounded cells behind a shared router; failure color is confined to A while B remains green.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this distinction when a shared Spark, Kafka, Kubernetes, or AWS-account platform has bursty tenants and leaders propose quota increases as the resilience fix.

**Practical example.** For Kafka, apply user/client-id quotas when one producer can monopolize broker throughput. For AWS-hosted Spark, protect tenant admission and concurrency first; choose separate accounts or bounded cells when deployments, state, poison data, or account-scoped limits must also be contained.

**How to decide.** Start with the cheapest control that covers the failure: headroom for aggregate exhaustion, tenant budgets for fairness, and cells for independent failure containment. Document the placement key, tested cell maximum, remaining shared dependencies, failover promise, and the spare capacity that promise requires.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
shared_limit=100; demand={'A':85,'B':20}; shared={'A':min(demand['A'],shared_limit),'B':min(demand['B'],max(0,shared_limit-demand['A']))}; shared['B_shortfall']=demand['B']-shared['B']; shared['failure_domain_tenants']=2
raised_limit=140; surge={'A':125,'B':20}; raised={'A':min(surge['A'],raised_limit),'B':min(surge['B'],max(0,raised_limit-surge['A']))}; raised['B_shortfall']=surge['B']-raised['B']; raised['failure_domain_tenants']=2
caps={'A':70,'B':30}; budgeted={name:min(surge[name],caps[name]) for name in ('A','B')}; budgeted['A_shortfall']=surge['A']-budgeted['A']; budgeted['B_shortfall']=surge['B']-budgeted['B']; budgeted['failure_domain_tenants']=2
cell_state={'A':'impaired','B':'healthy'}; cells={'A_served':0,'B_served':min(surge['B'],caps['B']),'impacted_tenants':1,'shared_router':'still_shared'}; decision={'shared':shared,'raised':raised,'budgeted':budgeted,'cells':cells,'rule':'headroom != fairness != isolation'}
```

1. In the 100-slot shared pool, A receives 85 and B receives 15; B is short 5 and both tenants share the boundary.

   Changed values: `{"shared_limit": 100, "demand": {"A": 85, "B": 20}, "shared": {"A": 85, "B": 15, "B_shortfall": 5, "failure_domain_tenants": 2}}`

2. The larger quota moves the threshold, but A's surge consumes the new headroom and B is still short 5.

   Changed values: `{"raised_limit": 140, "surge": {"A": 125, "B": 20}, "raised": {"A": 125, "B": 15, "B_shortfall": 5, "failure_domain_tenants": 2}}`

3. Tenant budgets protect B's allocation, although a shared cluster or account failure can still affect both tenants.

   Changed values: `{"caps": {"A": 70, "B": 30}, "budgeted": {"A": 70, "B": 20, "A_shortfall": 55, "B_shortfall": 0, "failure_domain_tenants": 2}}`

4. Independent cells contain A's modeled failure to one tenant; the router remains explicitly shared.

   Changed values: `{"cell_state": {"A": "impaired", "B": "healthy"}, "cells": {"A_served": 0, "B_served": 20, "impacted_tenants": 1, "shared_router": "still_shared"}, "decision": {"shared": {"A": 85, "B": 15, "B_shortfall": 5, "failure_domain_tenants": 2}, "raised": {"A": 125, "B": 15, "B_shortfall": 5, "failure_domain_tenants": 2}, "budgeted": {"A": 70, "B": 20, "A_shortfall": 55, "B_shortfall": 0, "failure_domain_tenants": 2}, "cells": {"A_served": 0, "B_served": 20, "impacted_tenants": 1, "shared_router": "still_shared"}, "rule": "headroom != fairness != isolation"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs deterministic allocation over one authored scenario. It proves the arithmetic shown, not scheduler, Kafka, AWS, failover, or cell behavior in a real platform.

## Explore (remaining exploration time)

Move through shared capacity, raised headroom, per-tenant budgets, and separate cells. Before each view, predict B's served slots and how many tenants share the relevant failure boundary.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed demands and caps as the executed Python replay. It does not contact AWS, Kafka, Spark, or Kubernetes; it does not model queueing, scheduler policy, throttling delay, partitions, state movement, cell placement, or cost. First-come allocation is deliberately simple. Per-tenant budgets can waste idle capacity unless borrowing is designed. Cells do not remove shared routers, identity, DNS, artifacts, or control planes. A cell failure is modeled as total loss, and the model does not claim that B can absorb A without explicit evacuation capacity and tested data movement.

## Quiz (4 minutes)

1. The shared limit rises from 100 to 140 while A's demand rises from 85 to 125 and B still needs 20. Under the example's first-come policy, what happens to B?
   - B still receives 15 and remains short 5
   - B receives 20 because the quota increased
   - B is isolated from A's demand

2. Why is a per-tenant quota not the same as a cell?
   - It can enforce fairness while tenants still share deployment, account, control-plane, and state failure modes
   - Tenant quotas always create separate AWS accounts
   - Cells only change billing labels

3. When can a cell design still fail to isolate tenants?
   - When the router, shared state, identity path, or cross-cell synchronization becomes a critical shared dependency
   - Whenever cells have fixed capacity
   - Only when tenant demand is below quota

4. For one shared data-platform resource, name the aggregate quota, tenant identity, fairness control, and failure boundary. Which failure does each control actually cover?
5. Draft a cell-placement rule for a bursty tenant. Include tested cell maximum, evacuation promise, spare-capacity calculation, and one shared dependency that remains outside the cell.

<details><summary>Answer key — attempt first</summary>

1. B still receives 15 and remains short 5. A consumes 125 of 140 slots, leaving 15. Raising the aggregate ceiling did not reserve capacity for B.

2. It can enforce fairness while tenants still share deployment, account, control-plane, and state failure modes. Admission limits protect a resource allocation. A cell is a bounded failure domain with independent operation and deployment.

3. When the router, shared state, identity path, or cross-cell synchronization becomes a critical shared dependency. Cells reduce scope of impact; they do not make shared dependencies disappear. Those dependencies must be minimized and designed explicitly.

</details>

## Sources

- [AWS Service Quotas User Guide](https://docs.aws.amazon.com/servicequotas/latest/userguide/) — Current AWS primary documentation checked December 18, 2026. Service quotas are maximum values for resources or operations, scoped by account, resource, or Region; some are adjustable.; checked 2026-12-18.
- [AWS Well-Architected REL10-BP03: Use bulkhead architectures](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel10-bp03.html) — Current AWS primary guidance checked December 18, 2026. Cells should be independent, bounded, avoid shared state, and minimize cross-cell interaction.; checked 2026-12-18.
- [AWS Well-Architected: Cell placement](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/cell-placement.html) — Current AWS primary guidance checked December 18, 2026. Placement should monitor cell capacity and quotas and retain enough gap for the intended failover strategy.; checked 2026-12-18.
- [AWS Well-Architected: Resilience of the cell router](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/about-resilience-of-the-cell-router.html) — Current AWS primary guidance checked December 18, 2026. The routing layer is itself a shared component and must be designed for resilience.; checked 2026-12-18.
- [Apache Kafka 4.2 basic operations: quotas](https://kafka.apache.org/42/operations/basic-kafka-operations/) — Apache Kafka 4.2 primary operations documentation checked December 18, 2026. User and client-id quotas can bound high-volume clients and protect broker resources.; checked 2026-12-18.
