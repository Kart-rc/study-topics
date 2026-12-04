# A root cause must predict the counterfactual—not just fit the timeline

Distinguished Engineer · Day71 · 15 minutes

Use exposure contrast, rollback response, and recovery verification to accept, reject, or split a causal diagnosis.

## Recall (2 minutes)

<p><a href="../Day31/distinguished-engineer.html">Day31: The failover button must survive the outage</a></p><p>Why pre-provision routing controls before an outage?</p><details><summary>Recall first, then reveal the refresher</summary><p>Incident-time switching should not depend on resource creation. Configuration is a control-plane activity that may be unavailable during disruption.</p></details><p><a href="../Day38/distinguished-engineer.html">Day38: A risk acceptance needs an owner, a trigger, and an expiry</a></p><p>R-42 is only 20 days old, but the service becomes public. What happens?</p><details><summary>Recall first, then reveal the refresher</summary><p>Reassess immediately because the evidence trigger changed. Expiry is the latest review, not protection from material change.</p></details>

## Understand (4 minutes)

Imagine opening an umbrella just before the rain stops. The timing fits a story—umbrella, then dry pavement—but the umbrella did not stop the weather. Sequence is useful evidence; it is not yet causality.

Production diagnosis has the same trap. A deployment that precedes a latency spike is a candidate cause. Stronger evidence asks what the claim predicts: did unexposed traffic stay healthy, did rollback remove the symptom, and did the service return to its prior baseline? If rollback helps but does not restore the baseline, the change may be a contributor rather than the whole cause.

New development. OpenAI reported in November 2026 that early performance-investigation agents often stopped at the first plausible diagnosis. Its system added a separate adversarial session to challenge the explanation with counterfactuals, then verified recovery after deployment. This is a recent vendor engineering case—not universal proof that one workflow fits every incident.



A synthetic shared query service normally runs at 0.90 seconds p99. At 10:05, cache-v3 reaches half the fleet. At 10:08, exposed requests measure 2.40 seconds while the control group measures 0.95 seconds. The timeline makes the cache change plausible; the exposure contrast makes it a likely contributor.

Rolling back cache-v3 lowers p99 to 1.55 seconds—not the 0.90-second baseline. Declaring victory would hide a residual regression. A second investigation finds an undersized connection pool; correcting it returns p99 to 0.92 seconds. The disciplined conclusion is two causes: resolve the cache regression, open or retain a separate pool task, and close only after recovery is verified against the original baseline.



## Read the visual

The four lanes keep the 0.90-second baseline fixed while evidence accumulates. The control lane tests exposure, the after-test lane shows partial rollback and final recovery, and the status card deliberately changes from plausible to contributor to split diagnosis rather than jumping straight to one root cause.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use counterfactual diagnosis when a deployment, configuration change, model update, data skew event, or dependency incident lines up with a production symptom but the blast radius or recovery is incomplete.

**Practical example.** An AWS query tier serving Spark and Kafka-derived products slows immediately after a partial cache rollout. Control traffic, rollback response, and a known-good baseline reveal that the rollout explains only part of the regression.

**How to decide.** Mitigate the suspected contributor quickly, but keep causal claims provisional until predicted contrasts and recovery appear. Split residual symptoms into explicit work rather than stretching one root cause to explain everything.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
baseline={'p99_seconds':0.90}; timeline={'cache_v3_deploy':'10:05','latency_alert':'10:08','p99_seconds':2.40}
exposure={'cache_v3':2.40,'control':0.95}; contributor_likely=exposure['cache_v3'] > 2 * exposure['control']
rollback={'after_cache_rollback':1.55,'residual_above_baseline':round(1.55-baseline['p99_seconds'],2)}
recovery={'after_pool_fix':0.92}; decision={'cache_change':'contributor—rollback','residual':'separate pool investigation','close_when':'p99 returns near 0.90s baseline'}
```

1. Record the known-good baseline and timeline without promoting correlation into a final cause.

   Changed values: `{"baseline": {"p99_seconds": 0.9}, "timeline": {"cache_v3_deploy": "10:05", "latency_alert": "10:08", "p99_seconds": 2.4}}`

2. Contrast exposed and control cohorts to test whether the suspected change predicts different behavior.

   Changed values: `{"exposure": {"cache_v3": 2.4, "control": 0.95}, "contributor_likely": true}`

3. Rollback improves the symptom but leaves a 0.65-second residual, so split the diagnosis instead of declaring full recovery.

   Changed values: `{"rollback": {"after_cache_rollback": 1.55, "residual_above_baseline": 0.65}}`

4. Verify recovery after the second fix and attach both causal claims to the closure decision.

   Changed values: `{"recovery": {"after_pool_fix": 0.92}, "decision": {"cache_change": "contributor—rollback", "residual": "separate pool investigation", "close_when": "p99 returns near 0.90s baseline"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace uses fixed synthetic measurements. It does not query production telemetry, control for confounders, execute a rollback, or establish causal certainty.

## Explore (remaining exploration time)

Move through four evidence states. Before each reveal, predict what the current causal claim should imply for the control group, rollback, and recovery baseline.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model with deterministic, synthetic metrics—not OpenAI Performance Factory, Netflix Pensive AI, AWS telemetry, or a production experiment. Real counterfactuals can be confounded by shifting load, warmed caches, autoscaling, retries, or simultaneous changes. Rollback itself changes the system, observability may miss hidden cohorts, and returning near baseline requires a predefined tolerance. Preserve evidence, test competing explanations, and keep accountable human judgment.

## Quiz (4 minutes)

1. A latency spike begins immediately after a deployment. What is the strongest initial conclusion?
   - The deployment is a plausible candidate that needs discriminating evidence
   - The deployment is proven to be the sole root cause
   - Timing provides no useful evidence

2. Rollback lowers p99 from 2.40 seconds to 1.55 seconds, while the baseline was 0.90 seconds. What should the incident record say?
   - The change contributed, and a residual regression remains to investigate
   - Rollback disproved any effect from the change
   - The entire incident is resolved

3. Why compare final recovery with the pre-incident baseline?
   - To test whether the proposed fixes explain the whole observed regression
   - To guarantee the same incident can never recur
   - To replace the need for control cohorts

4. Choose a recent platform incident. Write one causal claim and three predictions it makes about an unexposed cohort, rollback, or recovery baseline.
5. Define a tolerance for ‘recovered’ before the next incident. Name the metric, window, cohort, and owner who decides whether a residual becomes separate work.

<details><summary>Answer key — attempt first</summary>

1. The deployment is a plausible candidate that needs discriminating evidence. Temporal order narrows the search, but exposure contrasts, rollback behavior, and recovery checks distinguish causality from coincidence.

2. The change contributed, and a residual regression remains to investigate. Partial recovery supports a contributing cause but falsifies the claim that it explains the complete symptom.

3. To test whether the proposed fixes explain the whole observed regression. A fix proposal predicts recovery. A remaining gap is evidence for an incomplete diagnosis, a changed baseline, or a measurement problem.

</details>

## Sources

- [OpenAI: How OpenAI’s Performance Factory keeps ChatGPT fast](https://openai.com/index/performance-factory/) — Recent primary engineering case; published November 19, 2026. Describes adversarial review of plausible diagnoses, counterfactual testing, human-reviewed fixes, and post-deployment recovery verification.; checked 2026-12-04.
- [Netflix TechBlog: Making Failure Diagnosis Reliable with Pensive AI](https://netflixtechblog.com/making-failure-diagnosis-reliable-with-pensive-ai) — Recent primary data-platform engineering case; published October 26, 2026. Describes bounded evidence extraction, diagnostic contracts, regression datasets, evaluation, caching, tracing, and controlled releases; resolved support threads are useful but imperfect ground truth.; checked 2026-12-04.
- [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) — Established primary practitioner foundation. Distinguishes symptoms from causes and black-box from white-box monitoring; checked December 4, 2026.; checked 2026-12-04.
