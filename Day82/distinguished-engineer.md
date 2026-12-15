# A platform is a capability graph—not an all-or-nothing destination

Distinguished Engineer · Day82 · 15 minutes

Let teams adopt useful platform capabilities without forcing one runtime, while preserving shared identity, metadata, audit, and support contracts across the resulting journeys.

## Recall (2 minutes)

<p><a href="../Day46/distinguished-engineer.html">Day46: Scaling lead time spends headroom before new capacity arrives</a></p><p>Capacity is 1,000 rps, growth 70 rps/min, and lead time four minutes. What is the latest deterministic trigger?</p><details><summary>Recall first, then reveal the refresher</summary><p>720 rps. Reserve 70×4=280 rps of headroom: 1,000−280=720.</p></details><p><a href="../Day20/distinguished-engineer.html">Day20: Keep checkout, drop recommendations: design a tested degraded mode</a></p><p>Recommendations take 4 seconds. First containment?</p><details><summary>Recall first, then reveal the refresher</summary><p>Bound call and omit them. Bound the optional branch.</p></details>

## Understand (4 minutes)

A city transit card works on buses, trains, and ferries. It gives each route a shared payment and identity contract; it does not force every passenger onto the same vehicle. An internal platform should work the same way.

Suppose a platform's first golden path creates an EKS service with CI, identity, and observability. That is valuable for a Kafka API team. It is not automatically the right destination for an EMR batch pipeline or a Lambda ingestion job. If adoption means “move the whole workload to EKS,” useful shared capabilities become trapped behind an unrelated runtime decision.

Model the platform as a capability graph. Teams can consume identity, CI, policy checks, artifact management, or observability through stable contracts, then choose a supported runtime journey. The graph still needs cohesion: common resource identity, ownership metadata, audit fields, lifecycle rules, and support boundaries. Otherwise “composable” becomes a pile of tools that every team must integrate itself.

Current guidance. AWS's 2026 internal developer platform guidance explicitly recommends making use optional while the platform matures and allowing teams to adopt specific capabilities. DORA's platform-engineering guidance warns against big-bang and one-size-fits-all platforms. CNCF treats a platform as a product whose capabilities should be chosen with users and tied to their value streams. Architecture claim. The Distinguished Engineer's job is to define the capability seams and shared contracts so progressive adoption reduces friction without creating permanent fragmentation.



Three synthetic teams need eleven capability instances in total. EMR batch needs identity, CI, and observability. Kafka on EKS needs identity, CI, container deployment, and observability. Lambda ingestion needs identity, CI, serverless deployment, and observability.

A new portal with no completed journeys serves zero of eleven needs. Requiring the EKS path serves the Kafka team: four of eleven needs and one of three teams. Exposing all five capabilities independently serves eleven of eleven, but without shared contracts each team writes a bespoke bridge for identity, ownership, and audit metadata.

The capability graph keeps the independent runtime paths and adds one shared contract: resource ID, owner, environment, change ID, policy result, and support tier use the same meanings everywhere. All three teams can adopt useful pieces, and platform operators can trace and support the journeys consistently. This is not permission for unlimited variants; a capability must earn support with repeated demand, a named owner, and an operational contract.



## Read the visual

The visual answers whether platform flexibility actually removes integration work. The empty portal serves 0/11 needs. The forced EKS bundle serves one team and 4/11. Loose capabilities serve all three teams and 11/11, but three bespoke bridges appear. The contracted graph keeps 11/11 coverage while shared resource, ownership, lifecycle, change, and audit meanings reduce the toy bridge count to zero.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use a capability graph when platform customers span materially different runtimes or migration stages—EKS services, Lambda functions, EMR/Spark jobs, managed SaaS, and legacy workloads—but still need common delivery, security, and observability controls.

**Practical example.** Let a Spark team adopt workload identity, GitHub Actions policy gates, and OpenTelemetry conventions without first moving its compute to EKS. Let the Kafka service use those same contracts plus the container-deployment journey, and let Lambda use a serverless journey.

**How to decide.** List repeated user jobs, separate shared capabilities from runtime-specific journeys, and define the metadata and lifecycle contract that joins them. Start with one proven journey, expose independently useful seams, and expand from measured pull. Keep a full golden path for the common case; do not turn every tool choice into a supported platform capability.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
teams={'emr':{'identity','ci','observability'},'eks':{'identity','ci','container','observability'},'lambda':{'identity','ci','serverless','observability'}}; total_needs=sum(map(len,teams.values())); portal={'teams':0,'needs':0}
eks_bundle={'identity','ci','container','observability'}; bundle_adopters=['eks']; forced={'teams':len(bundle_adopters),'needs':len(teams['eks'])}
available=set().union(*teams.values()); loose={'teams':sum(needs<=available for needs in teams.values()),'needs':sum(len(needs & available) for needs in teams.values()),'bespoke_bridges':len(teams)}
shared_contract={'resource_id','owner_lifecycle','change_audit'}; graph={'teams':loose['teams'],'needs':loose['needs'],'bespoke_bridges':0,'shared_contracts':len(shared_contract)}; decision={'portal':portal,'forced':forced,'loose':loose,'graph':graph}
```

1. The three teams have eleven capability needs. A portal alone completes no journey.

   Changed values: `{"total_needs": 11, "portal": {"teams": 0, "needs": 0}}`

2. The forced bundle serves the EKS team and four of eleven needs. The runtime choice blocks partial adoption for the other teams.

   Changed values: `{"bundle_adopters": ["eks"], "forced": {"teams": 1, "needs": 4}}`

3. Loose components cover every need, but integration responsibility has moved to three teams.

   Changed values: `{"loose": {"teams": 3, "needs": 11, "bespoke_bridges": 3}}`

4. A common contract preserves the independent runtime paths while removing the toy model's bespoke bridges.

   Changed values: `{"graph": {"teams": 3, "needs": 11, "bespoke_bridges": 0, "shared_contracts": 3}, "decision": {"portal": {"teams": 0, "needs": 0}, "forced": {"teams": 1, "needs": 4}, "loose": {"teams": 3, "needs": 11, "bespoke_bridges": 3}, "graph": {"teams": 3, "needs": 11, "bespoke_bridges": 0, "shared_contracts": 3}}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs set arithmetic over three authored team profiles. It does not deploy or evaluate an internal developer platform, its security, reliability, cost, or developer experience.

## Explore (remaining exploration time)

Move from an empty portal to a forced EKS bundle, then to loose components and finally a contracted capability graph. Predict how many team needs are served and where integration work moves.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same three teams and eleven fixed capability needs as the executed Python replay. It does not run Backstage, EKS, EMR, Lambda, CI, IAM, or an observability system. A binary 'served' flag ignores feature depth, migration effort, security review, reliability, cost, versioning, regional support, and user skill. The claim that a shared contract removes bespoke bridges assumes each capability actually implements that contract. Composability can increase cognitive load if the platform exposes too many choices or fails to maintain end-to-end golden paths.

## Quiz (4 minutes)

1. The EKS golden path works well, but the EMR team only wants CI and observability. What is the strongest next move?
   - Expose those capabilities through supported contracts without requiring an EKS migration
   - Declare the EMR team noncompliant until it moves runtimes
   - Clone the entire platform for EMR

2. Why is a collection of independent tools not yet a capability graph?
   - Teams still need shared identity, ownership, audit, lifecycle, and support contracts across the tools
   - Every capability must use the same programming language
   - A graph requires all workloads to run on Kubernetes

3. Where can progressive capability adoption become harmful?
   - When too many supported variants erase the golden path, increase cognitive load, or lack owners and lifecycle guarantees
   - Whenever more than one runtime exists
   - When a team adopts observability before deployment automation

4. Map one platform journey your teams use. Separate the shared capabilities from the runtime-specific step, then identify the capability that could be adopted independently next week.
5. Define the minimum shared contract across two runtime journeys: resource identity, owner, lifecycle, change evidence, policy result, and support tier. Name one variant you would deliberately refuse to support.

<details><summary>Answer key — attempt first</summary>

1. Expose those capabilities through supported contracts without requiring an EKS migration. Progressive capability adoption delivers shared value without coupling it to an unrelated compute migration.

2. Teams still need shared identity, ownership, audit, lifecycle, and support contracts across the tools. The graph's value comes from both useful seams and the common contracts that make end-to-end journeys operable.

3. When too many supported variants erase the golden path, increase cognitive load, or lack owners and lifecycle guarantees. Composability is bounded by support capacity and coherent user journeys; unlimited choice recreates platform friction.

</details>

## Sources

- [AWS Prescriptive Guidance: Building an internal developer platform on AWS](https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/internal-developer-platform/internal-developer-platform.pdf) — AWS primary guidance, copyright 2026 and checked December 15, 2026. Recommends starting with one journey, making use optional while patterns mature, and allowing teams to adopt specific platform capabilities.; checked 2026-12-15.
- [DORA capability guide: Platform engineering](https://dora.dev/capabilities/platform-engineering/) — DORA primary research guidance last updated January 12, 2026 and checked December 15, 2026. Treats platforms as internal products and warns against big-bang, one-size-fits-all, and assumption-led platform development.; checked 2026-12-15.
- [CNCF TAG App Delivery: Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) — Current CNCF primary community guidance checked December 15, 2026. Recommends choosing early capabilities with partner teams, treating the platform as a product, and demonstrating impact on product value streams.; checked 2026-12-15.
- [CNCF TAG App Delivery: Platform Engineering Maturity Model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) — Current CNCF primary community guidance checked December 15, 2026. Frames platform maturity across adoption, interfaces, operations, investment, and measurement, and explicitly says the model is contextual rather than a rigid formula.; checked 2026-12-15.
