# A review fleet needs different failure modes—not more copies

Distinguished Engineer · Day70 · 15 minutes

Design an AI review portfolio that separates independent recall, correlated blind spots, aggregation noise, and change risk before choosing review depth.

## Recall (2 minutes)

<p><a href="../Day43/distinguished-engineer.html">Day43: Steer common work, block catastrophic work, and recover the rest</a></p><p>A public bucket is always forbidden and machine-detectable. Best primary control?</p><details><summary>Recall first, then reveal the refresher</summary><p>A hard guardrail. A deterministic catastrophic condition should be blocked before it crosses the boundary.</p></details><p><a href="../Day15/distinguished-engineer.html">Day15: Two windows, one page: alert on sustained budget burn</a></p><p>Why does the brief spike not page at the default threshold?</p><details><summary>Recall first, then reveal the refresher</summary><p>The short window is high but the long window is only 2×. Both windows must cross the threshold; the long window rejects a short-lived burst.</p></details>

## Understand (4 minutes)

An airport does not improve security by placing three identical metal detectors in a row. The second may catch a random miss, but none checks identity or sees inside a bag. Different controls cover different failure modes.

The same distinction matters for AI code review. Repeating one reviewer can improve the chance of catching a bug only when runs are sufficiently independent. A fixed prompt, model, tools, and context can preserve the same blind spots. Complementary reviewers—security, data consistency, operability—can widen coverage, while an aggregation step deduplicates findings and rechecks noisy claims. A Distinguished Engineer chooses that portfolio by change risk, not by maximizing agent count on every pull request.

New development. GitHub reported on November 30, 2026 that mixed-model review improved critical grounded recall over repeated same-model review in its ReviewBench experiment at a fixed budget. That is useful vendor evidence, not a universal constant. Your repository still needs its own labeled defects, precision/recall measures, latency budget, and escape path for human judgment.



A synthetic pull request changes a shared ledger service, its IAM check, a Kafka retry path, and a schema migration. Five seeded defects carry different impact weights: cross-tenant authorization (5), duplicate ledger effect (5), incompatible schema (4), retry storm (3), and missing incident correlation (1).

One general reviewer finds the duplicate effect and schema break: 9 of 18 weighted risk points. Three runs of the same family also notice the correlation gap, but still miss authorization and retry behavior: 10 of 18. Three complementary reviewers find the four high-impact defects: 17 of 18. A targeted invariant test then catches the final observability defect. The decision is not “always use the largest fleet.” Routine changes get a cheap reviewer plus deterministic tests; this cross-domain change gets mixed reviewers, aggregation, targeted invariants, and an accountable human owner for residual risk.



## Read the visual

The defect board keeps the five seeded failure modes fixed while the review portfolio changes. Green shows observed defects; red shows remaining blind spots. The weighted bar prevents a cheap observability issue from counting the same as a cross-tenant authorization failure, and the raw-to-verified metric makes aggregation work visible.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use a review portfolio when agent-generated change volume exceeds human line-by-line capacity and important pull requests cross security, data-consistency, reliability, or compliance boundaries.

**Practical example.** A platform agent edits IAM policy evaluation, Kafka retry logic, and a Delta or Snowflake schema migration in one pull request. One general reviewer may be fluent yet weak in one of those domains.

**How to decide.** Start with deterministic tests and one economical reviewer for small reversible changes. Add genuinely complementary reviewers and cohesive aggregation for high-impact cross-domain changes. Keep an explicit human decision for residual risk, regulated controls, and irreversible actions; more agents are not a substitute for ownership.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
risk={'cross_tenant_auth':5,'duplicate_effect':5,'schema_break':4,'retry_storm':3,'missing_correlation':1}
repeated={'found':['duplicate_effect','schema_break','missing_correlation'],'raw_comments':11,'cost':0.90,'minutes':5}
mixed={'found':['cross_tenant_auth','duplicate_effect','schema_break','retry_storm'],'raw_comments':10,'verified_comments':6,'cost':2.40,'minutes':8}; weighted_coverage=sum(risk[k] for k in mixed['found'])
decision={'routine':'one reviewer plus deterministic tests','high_risk':'mixed reviewers, aggregation, and targeted invariants','residual_risk_owner':'human change owner'}
```

1. Weight the seeded failure modes by impact before comparing review portfolios.

   Changed values: `{"risk": {"cross_tenant_auth": 5, "duplicate_effect": 5, "schema_break": 4, "retry_storm": 3, "missing_correlation": 1}}`

2. Record what three same-family runs find; repeated samples add one low-impact result but share two important blind spots.

   Changed values: `{"repeated": {"found": ["duplicate_effect", "schema_break", "missing_correlation"], "raw_comments": 11, "cost": 0.9, "minutes": 5}}`

3. Use complementary lenses, aggregate their comments, and calculate coverage using impact rather than finding count.

   Changed values: `{"mixed": {"found": ["cross_tenant_auth", "duplicate_effect", "schema_break", "retry_storm"], "raw_comments": 10, "verified_comments": 6, "cost": 2.4, "minutes": 8}, "weighted_coverage": 17}`

4. Choose review depth by risk tier and keep a named owner for what the harness cannot prove.

   Changed values: `{"decision": {"routine": "one reviewer plus deterministic tests", "high_risk": "mixed reviewers, aggregation, and targeted invariants", "residual_risk_owner": "human change owner"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace uses deterministic synthetic findings. It does not call an AI reviewer, measure real precision or recall, run repository tests, or establish production safety.

## Explore (remaining exploration time)

Switch among four review portfolios. Before revealing each state, predict which seeded defects remain invisible, how much weighted risk is covered, and whether the extra latency and cost match the change tier.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model with deterministic, synthetic findings—not GitHub Copilot code review, ReviewBench, or a production evaluation. Real reviewer outputs are stochastic and correlated; defect labels are incomplete; precision and recall depend on prompts, models, tools, repository context, and time. Aggregation can suppress a correct singleton finding, and 100% on seeded defects does not prove safety. Calibrate on your own changes and preserve deterministic tests, human ownership, rollout controls, and observability.

## Quiz (4 minutes)

1. A reviewer has a 60% chance of finding one bug per run. Why can you not automatically claim three runs give 94% recall in your repository?
   - The calculation assumes sufficiently independent misses; shared prompts, models, tools, and context can correlate them
   - Probability never applies to reviews
   - Three reviewers always find every bug

2. Why aggregate the outputs of complementary reviewers before presenting them to an engineer?
   - To deduplicate findings, verify claims, and control false-positive noise
   - To guarantee every singleton finding is wrong
   - To hide which reviewer found an issue

3. The synthetic tiered portfolio catches all five seeded defects. What is the safest conclusion?
   - It covered this seeded set; unseeded and correlated blind spots still require rollout controls and ownership
   - The change is proven safe in production
   - Human judgment and deterministic tests are now unnecessary

4. Choose one high-risk pull request type in your platform. Name three reviewer lenses that fail differently, the deterministic invariants they cannot replace, and the owner who accepts residual risk.
5. Define the evidence you would collect for 30 days: seeded critical recall, precision, ignored findings, review latency, cost, escaped defects, and one stop or downgrade trigger.

<details><summary>Answer key — attempt first</summary>

1. The calculation assumes sufficiently independent misses; shared prompts, models, tools, and context can correlate them. The formula 1 − (1 − p)^n is useful only for the modeled event and independence assumption. Correlated blind spots reduce the gain.

2. To deduplicate findings, verify claims, and control false-positive noise. Multiple lenses create overlaps and noise. Cohesive aggregation can consolidate and recheck them, though it can also suppress a valuable minority finding.

3. It covered this seeded set; unseeded and correlated blind spots still require rollout controls and ownership. Seed coverage is evidence, not completeness. The label set, environment, reviewers, and runtime paths all have limits.

</details>

## Sources

- [GitHub Blog: More agents, fewer blind spots—Inside GitHub Copilot code review](https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/) — Recent primary engineering case; published November 30, 2026. Reports independent-review probability, diminishing returns from same-model repetition, mixed-model ReviewBench results, cohesive aggregation, and production tier tradeoffs. Vendor results are contextual, not universal.; checked 2026-12-03.
- [OpenAI: Harness engineering—leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) — Primary practitioner case; published February 2026. Describes human attention and QA as bottlenecks, making applications and observability legible to agents, and encoding feedback loops and controls in the repository.; checked 2026-12-03.
- [Google Cloud: 2025 DORA State of AI-assisted Software Development](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report) — Primary research summary; published September 23, 2025. Reports survey associations between AI adoption, throughput, product performance, and lower delivery stability. These are population-level associations, not causal proof for one review design.; checked 2026-12-03.
