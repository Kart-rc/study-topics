# Two safe changes can make one unsafe system—test their composition

Distinguished Engineer · Day68 · 15 minutes

Review independently safe changes at the shared state boundary, protect one ownership invariant, and block combinations that create a controller conflict.

## Recall (2 minutes)

<p><a href="../Day14/distinguished-engineer.html">Day14: Three copies, one mistake: correlated failure</a></p><p>Bad v2 reaches all three cells at once. How many independent software-version outcomes were tested?</p><details><summary>Recall first, then reveal the refresher</summary><p>One shared outcome. All cells received the same risky change together, so the rollout created one shared failure cause.</p></details><p><a href="../Day30/distinguished-engineer.html">Day30: An operational-readiness review is evidence, residual risk, and owners</a></p><p>The restore checkbox is empty. What should the ORR record?</p><details><summary>Recall first, then reveal the refresher</summary><p>Residual risk, owner, due date, and launch decision. A backup is not restore evidence; unresolved risk must stay visible.</p></details>

## Understand (4 minutes)

Two renovation crews work safely alone. One moves a wall; the other reroutes a wire. If they never compare plans, the wall crew can drill through the wire. Local approval did not prove the combined renovation was safe.

Platform changes behave the same way. An architecture review should ask not only “does each change work?” but also “what new state exists when these changes meet?” Focus on shared ownership boundaries: fields, queues, schemas, controllers, and rollout windows touched by more than one change. Name an invariant—something that must remain true—and test the risky combinations against it. This is a targeted composition test, not an attempt to test every possible pair in the company.



A synthetic GitOps platform normally leaves replica count to the autoscaler. The autoscaler raises a login workload to 12 replicas; GitOps preserves 12. Change A converts the workload from a Deployment to a Rollout. Change B rewrites the diff-exclusion rules. Each passes alone. Together, the new workload type misses the new exclusion rule, so GitOps writes the minimum value 2. The autoscaler raises it to 12; the next sync writes 2 again.

The review invariant is plain: deployment automation must not write an autoscaler-owned replica field. A four-cell composition test checks baseline, A, B, and A+B. The combined cell fails before production, so the rollout is blocked until field ownership is explicit.



## Read the visual

The visual answers: who owns the live replica count after each controller acts? Baseline and isolated states end at 12. The combined timeline visibly oscillates 12 → 2 because two controllers write one field. The guarded state adds the missing A+B matrix cell and blocks the ownership violation before production.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use composition testing when concurrent changes touch the same resource, schema, ownership rule, controller loop, dependency, or deployment window—even if different teams own the changes.

**Practical example.** One platform team changes a Kubernetes workload kind while another changes GitOps diff rules; or one data team changes a table schema while another changes the backfill writer during the same window.

**How to decide.** List the shared state and its owner, define one observable invariant, then test only the high-risk combinations. For changes with no shared state or timing dependency, normal local and contract tests are usually enough.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
baseline={'kind':'Deployment','hpa_target':12,'gitops_action':'preserve','replicas':12}
isolated={'change_a':{'kind':'Rollout','replicas':12},'change_b':{'diff_rule':'new exclusions','replicas':12}}
combined={'kind':'Rollout','diff_rule':'new exclusions','after_hpa':12,'after_gitops_sync':2,'invariant_holds':False}
decision={'action':'block combined rollout','test':'compose changes at shared controller','invariant':'GitOps must not write HPA-owned replicas'}
```

1. Record the healthy ownership rule: the autoscaler writes replicas and GitOps preserves the field.

   Changed values: `{"baseline": {"kind": "Deployment", "hpa_target": 12, "gitops_action": "preserve", "replicas": 12}}`

2. Both changes pass alone, which is useful evidence but not evidence about their interaction.

   Changed values: `{"isolated": {"change_a": {"kind": "Rollout", "replicas": 12}, "change_b": {"diff_rule": "new exclusions", "replicas": 12}}}`

3. Compose the changes and expose the new behavior: GitOps now overwrites autoscaler-owned state.

   Changed values: `{"combined": {"kind": "Rollout", "diff_rule": "new exclusions", "after_hpa": 12, "after_gitops_sync": 2, "invariant_holds": false}}`

4. Turn the failure into a release gate and a durable ownership invariant, not a request for more local testing.

   Changed values: `{"decision": {"action": "block combined rollout", "test": "compose changes at shared controller", "invariant": "GitOps must not write HPA-owned replicas"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace is a synthetic ownership model. It does not run Kubernetes, Argo CD, or Spotify infrastructure, and it covers one known interaction rather than all concurrent behavior.

## Explore (remaining exploration time)

Move through baseline, isolated, combined, and guarded states. Predict the replica count after each controller acts, then name the shared boundary and invariant for two real changes in your platform.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local teaching model, not Spotify's deployment system and not a live Kubernetes or Argo CD test. Its replica values, adapters, and controller steps are synthetic. A four-cell matrix covers one known interaction, not emergent behavior across every controller, region, or dependency. Real systems need representative environments, concurrency and recovery tests, observable field ownership, staged rollout, an emergency pause, and rollback or reconciliation procedures.

## Quiz (4 minutes)

1. Change A and Change B pass separately, but together GitOps repeatedly writes replicas from 12 to 2. What evidence is missing?
   - A composition test at the shared replica-ownership boundary
   - More isolated unit tests for A
   - A larger minimum replica count only

2. Why did the isolated tests miss this failure?
   - The workload-kind change and exclusion-rule change created a new lookup path only when combined
   - Autoscaling cannot be tested
   - GitOps systems never support Rollouts

3. Must a platform test every possible pair of changes?
   - No; prioritize combinations sharing state, ownership, dependencies, or rollout timing
   - Yes; exhaustive pair testing is always feasible
   - No; independent tests are always sufficient

4. Name two planned changes in your data platform. What exact field, schema, queue, controller, dependency, or rollout window could make them interact?
5. Write one observable invariant and the smallest combination matrix that would test it. What emergency pause or rollback handles the behavior you did not predict?

<details><summary>Answer key — attempt first</summary>

1. A composition test at the shared replica-ownership boundary. The failure exists only in the combined state. Raising the minimum may soften impact but leaves conflicting controllers and hidden ownership.

2. The workload-kind change and exclusion-rule change created a new lookup path only when combined. Neither isolated state exercised the new workload type through the new exclusion rule, so the ownership violation was absent.

3. No; prioritize combinations sharing state, ownership, dependencies, or rollout timing. Composition testing is risk-driven. Shared boundaries select the combinations; staged rollout and recovery controls handle residual uncertainty.

</details>

## Sources

- [Spotify Engineering: September 29 Outage Incident Report—What we learnt](https://engineering.atspotify.com/2026/11/september-29-outage-incident-report-what-we-learnt) — Recent primary incident report; published November 27, 2026. Describes two independently tested deployment-platform changes that conflicted when combined, repeated overwriting of autoscaler-managed replicas, recovery load, and planned safeguards.; checked 2026-11-28.
- [Kubernetes: Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) — Maintained primary documentation. Explains that the HPA controller periodically adjusts the desired scale of a target workload from observed metrics.; checked 2026-11-28.
- [Argo CD: Sync Options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) — Maintained primary documentation. Shows reconciliation behavior and an official pattern for ignoring a desired-state replicas field during sync.; checked 2026-11-28.
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/) — Maintained practitioner foundation, updated November 16, 2026. Frames architecture review as a constructive decision conversation and recommends shared mechanisms plus automated fitness functions and guardrails.; checked 2026-11-28.
