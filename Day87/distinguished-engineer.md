# Ninety-nine percent migrated is still two platforms—decommission to realize value

Distinguished Engineer · Day87 · 15 minutes

Treat source-platform retirement as a migration deliverable, using explicit acceptance, fallback, dependency, retention, and ownership evidence before shutdown.

## Recall (2 minutes)

<p><a href="../Day22/distinguished-engineer.html">Day22: The service is green; the business is not recovered yet</a></p><p>Pipeline is green; customer rows remain wrong. Status?</p><details><summary>Recall first, then reveal the refresher</summary><p>Technical service restored; business recovery open. Availability and durable business state are different outcomes.</p></details><p><a href="../Day38/distinguished-engineer.html">Day38: A risk acceptance needs an owner, a trigger, and an expiry</a></p><p>R-42 is only 20 days old, but the service becomes public. What happens?</p><details><summary>Recall first, then reveal the refresher</summary><p>Reassess immediately because the evidence trigger changed. Expiry is the latest review, not protection from material change.</p></details>

## Understand (4 minutes)

Moving out of a house is not finished when 99 boxes reach the new address. If one essential appliance, one insurance policy, and the old utility account remain, you still operate two homes. Platform migrations have the same last-mile trap.

A team may move almost every workflow and still pay the old platform's fixed cost, patch it, monitor it, keep staff on call, and preserve two recovery procedures. Traffic moved is a useful progress measure; it is not the closure condition. A migration realizes value only when the old operating path can be safely removed.

Decommissioning needs evidence. The new workload must meet its approved reliability, performance, security, and operational requirements. The fallback period must end deliberately. Active consumers and shared dependencies must be zero or explicitly retained. Historical data must meet retention obligations. Monitoring, schedules, DNS, certificates, backups, licenses, asset records, and support ownership must be updated so the old system cannot quietly relaunch or remain as shadow infrastructure.

Foundation. Martin Fowler's Strangler Fig describes gradual replacement rather than a risky wholesale rewrite. AWS guidance covers incremental database migration and controlled application retirement. New development. Microsoft updated its Cloud Adoption Framework migration-evaluation and decommissioning guidance on December 1, 2026, making acceptance, fallback expiry, remaining dependencies, preservation, reclamation, documentation, and owner approval explicit closure criteria. Architecture claim. A Distinguished Engineer should publish a migration scorecard with two separate measures: traffic moved and old-path liabilities removed. This is a decision model, not a claim that every source resource should be deleted immediately.



A synthetic orchestration migration moves 100 workflows from a legacy scheduler to a new platform. The legacy platform costs $60k per month whenever it remains alive, plus $0.4k per active workflow. The new platform costs $25k fixed plus $0.25k per migrated workflow.

At baseline, all 100 workflows run on the legacy platform for $100k/month. With 80 migrated and 20 remaining, the organization operates both platforms for $113k/month. At 99 migrated, one hidden consumer keeps the source alive: old cost is $60.4k, new cost is $49.75k, and total cost is still $110.15k. The dashboard says 99% complete while the operating model still says two platforms.

After the final dependency is removed, the agreed fallback window ends, required data is archived, acceptance evidence passes, and the owner approves closure, the legacy fixed cost disappears. The new platform costs $50k/month. The example does not say “delete at 99%”; it shows why the final closure criteria deserve first-class engineering work.



## Read the visual

The visual keeps cost on one $0–$125k scale while the same 100 workflows move. At 80% and 99%, both red legacy and green new cost segments remain because two operating paths still exist. The 99% view makes the fixed legacy segment dominate its single remaining workflow. Only the closure view turns every evidence gate green, reduces paths from two to one, and removes the legacy fixed segment.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this model when a Step Functions-to-Airflow, scheduler, database, catalog, or streaming-platform migration reports high adoption but old infrastructure, on-call work, licenses, and support paths remain.

**Practical example.** For 5,000 workflows, track remaining schedules, inbound callers, downstream reads, fallback eligibility, retained history, runbook ownership, alarms, credentials, and cost commitments. A single monthly workflow can keep the old scheduler operational even when the traffic chart rounds to 100%. 

**How to decide.** Define closure criteria before the first wave. Separate workload acceptance from source retirement. Give every residual dependency an owner and deadline; use controlled shutdown or deny-new-work periods to expose hidden consumers. Archive what policy requires, then remove schedules and operational integrations so the old path cannot restart.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
legacy_fixed_k=60; legacy_per_workflow_k=0.4; new_fixed_k=25; new_per_workflow_k=0.25; baseline={'migrated':0,'remaining':100,'legacy_cost_k':100.0,'new_cost_k':0,'total_cost_k':100.0,'operating_paths':1}
migrated=80; remaining=20; wave={'migrated':migrated,'remaining':remaining,'legacy_cost_k':round(legacy_fixed_k+legacy_per_workflow_k*remaining,2),'new_cost_k':round(new_fixed_k+new_per_workflow_k*migrated,2)}; wave['total_cost_k']=round(wave['legacy_cost_k']+wave['new_cost_k'],2); wave['operating_paths']=2
migrated=99; remaining=1; straggler={'migrated':migrated,'remaining':remaining,'legacy_cost_k':round(legacy_fixed_k+legacy_per_workflow_k*remaining,2),'new_cost_k':round(new_fixed_k+new_per_workflow_k*migrated,2),'blocker':'one active dependency'}; straggler['total_cost_k']=round(straggler['legacy_cost_k']+straggler['new_cost_k'],2); straggler['operating_paths']=2
closure={'acceptance_passed':True,'fallback_expired':True,'active_dependencies':0,'required_history_archived':True,'owner_approved':True}; closed={'migrated':100,'remaining':0,'legacy_cost_k':0,'new_cost_k':round(new_fixed_k+new_per_workflow_k*100,2),'total_cost_k':50.0,'operating_paths':1}; decision={'baseline':baseline,'wave':wave,'straggler':straggler,'closure_evidence':closure,'closed':closed,'rule':'migration value requires safe source retirement'}
```

1. The legacy-only baseline runs 100 workflows for $100k per month through one operating path.

   Changed values: `{"legacy_fixed_k": 60, "legacy_per_workflow_k": 0.4, "new_fixed_k": 25, "new_per_workflow_k": 0.25, "baseline": {"migrated": 0, "remaining": 100, "legacy_cost_k": 100.0, "new_cost_k": 0, "total_cost_k": 100.0, "operating_paths": 1}}`

2. At 80% migrated, two fixed platforms raise monthly cost to $113k.

   Changed values: `{"migrated": 80, "remaining": 20, "wave": {"migrated": 80, "remaining": 20, "legacy_cost_k": 68.0, "new_cost_k": 45.0, "total_cost_k": 113.0, "operating_paths": 2}}`

3. At 99%, the final dependency still preserves two paths and $110.15k of monthly cost.

   Changed values: `{"migrated": 99, "remaining": 1, "straggler": {"migrated": 99, "remaining": 1, "legacy_cost_k": 60.4, "new_cost_k": 49.75, "blocker": "one active dependency", "total_cost_k": 110.15, "operating_paths": 2}}`

4. After every closure gate passes, controlled retirement removes the legacy fixed cost and returns to one operating path.

   Changed values: `{"closure": {"acceptance_passed": true, "fallback_expired": true, "active_dependencies": 0, "required_history_archived": true, "owner_approved": true}, "closed": {"migrated": 100, "remaining": 0, "legacy_cost_k": 0, "new_cost_k": 50.0, "total_cost_k": 50.0, "operating_paths": 1}, "decision": {"baseline": {"migrated": 0, "remaining": 100, "legacy_cost_k": 100.0, "new_cost_k": 0, "total_cost_k": 100.0, "operating_paths": 1}, "wave": {"migrated": 80, "remaining": 20, "legacy_cost_k": 68.0, "new_cost_k": 45.0, "total_cost_k": 113.0, "operating_paths": 2}, "straggler": {"migrated": 99, "remaining": 1, "legacy_cost_k": 60.4, "new_cost_k": 49.75, "blocker": "one active dependency", "total_cost_k": 110.15, "operating_paths": 2}, "closure_evidence": {"acceptance_passed": true, "fallback_expired": true, "active_dependencies": 0, "required_history_archived": true, "owner_approved": true}, "closed": {"migrated": 100, "remaining": 0, "legacy_cost_k": 0, "new_cost_k": 50.0, "total_cost_k": 50.0, "operating_paths": 1}, "rule": "migration value requires safe source retirement"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs deterministic cost arithmetic over one authored migration. It proves the displayed values, not real migration completeness, dependency discovery, savings, or permission to decommission.

## Explore (remaining exploration time)

Move from the legacy baseline through an 80% wave and a 99% straggler state, then apply the closure gates. Predict monthly cost and the number of operating paths before revealing each view.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed costs and workflow counts as the executed Python replay. It does not query AWS billing, Azure, schedulers, CMDBs, dependency graphs, or production traffic. The cost functions are authored and omit migration labor, data-transfer charges, contracts, taxes, shared allocation, and temporary discounts. Zero observed traffic does not prove zero dependency. Decommissioning can be unsafe when fallback, legal hold, retention, audit, recovery, downstream, or shared-infrastructure obligations remain. The model shows economic pressure for closure, not permission to delete resources.

## Quiz (4 minutes)

1. Ninety-nine workflows have migrated, but one active consumer still needs the legacy platform. What is the modeled monthly cost?
   - $110.15k because both fixed platforms remain
   - $50k because the migration dashboard rounds to 100%
   - $60.4k because the new platform is free during migration

2. Why is traffic moved insufficient as the migration closure measure?
   - It does not prove fallback expiry, zero dependencies, retained data, operational handover, or source retirement
   - Traffic percentages cannot be measured
   - Only database row counts can close a migration

3. When is removing the source platform unsafe even after traffic appears to be zero?
   - When retention, recovery, legal hold, hidden dependency, shared service, or approved fallback obligations remain
   - Whenever the new platform has lower cost
   - Only when the migration used incremental waves

4. Create two migration measures for one platform change: traffic moved and old-path liabilities removed. List the exact liabilities that can remain after the traffic metric reaches 99%.
5. Write a decommission gate for one legacy scheduler. Include acceptance evidence, fallback expiry, dependency proof, retained history, operational-tool removal, owner approval, and a controlled way to detect hidden consumers.

<details><summary>Answer key — attempt first</summary>

1. $110.15k because both fixed platforms remain. The one remaining dependency keeps $60.4k of legacy cost while the new platform costs $49.75k.

2. It does not prove fallback expiry, zero dependencies, retained data, operational handover, or source retirement. Adoption and decommission readiness answer different questions. Both need evidence and ownership.

3. When retention, recovery, legal hold, hidden dependency, shared service, or approved fallback obligations remain. Observed traffic is one signal. Closure must also satisfy obligations that may not produce current requests.

</details>

## Sources

- [Microsoft Cloud Adoption Framework: Migration evaluation and decommissioning](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migration/evaluation-decommission) — Microsoft primary guidance updated December 1, 2026 and checked December 20, 2026. It defines acceptance, fallback, dependency, preservation, reclamation, documentation, and approval criteria for source decommissioning.; checked 2026-12-20.
- [AWS Prescriptive Guidance: Best practices for retiring applications before decommissioning infrastructure](https://docs.aws.amazon.com/prescriptive-guidance/latest/migration-app-retirement-best-practices/best-practices.html) — Current AWS primary guidance checked December 20, 2026. It covers dependency removal, controlled shutdown, schedules, operational tooling, assets, networks, databases, storage, and backups.; checked 2026-12-20.
- [AWS Prescriptive Guidance: Migration strategy for relational databases](https://docs.aws.amazon.com/prescriptive-guidance/latest/strategy-database-migration/introduction.html) — Current AWS primary guidance checked December 20, 2026. Its incremental strategy moves independent consumers gradually and decommissions the legacy application after all consumers migrate.; checked 2026-12-20.
- [Martin Fowler: Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html) — Original pattern-author explanation checked December 20, 2026. It describes gradual replacement around clear outcomes rather than a wholesale rewrite.; checked 2026-12-20.
