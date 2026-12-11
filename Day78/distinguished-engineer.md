# No errors is not a green canary when almost nothing ran

Distinguished Engineer · Day78 · 15 minutes

Add an evidence floor and an explicit inconclusive outcome to progressive delivery, so a quiet canary cannot promote a change before it has had a real chance to fail.

## Recall (2 minutes)

<p><a href="../Day18/distinguished-engineer.html">Day18: Keep the reason, not just the verdict: architecture decision records</a></p><p>The requirement changes to 15 minutes. What follows immediately?</p><details><summary>Recall first, then reveal the refresher</summary><p>Start a review; ADR-8 is not accepted yet. An assumption change is evidence for review. It neither evaluates alternatives nor accepts a replacement.</p></details><p><a href="../Day34/distinguished-engineer.html">Day34: Let the data plane keep working when the control plane is sick</a></p><p>The control plane is down but data nodes have valid version 17. Desired behavior?</p><details><summary>Recall first, then reveal the refresher</summary><p>Continue existing traffic on version 17 and block management changes. Static stability preserves known-good service while management is impaired.</p></details>

## Understand (4 minutes)

Imagine tasting one spoonful from a large pot of soup. Finding no peppercorn in that spoon does not prove the pot has no peppercorns. It may only mean the sample was tiny.

A canary release can make the same mistake. Suppose a new Kafka replay worker processes 20 events and reports zero errors. Its observed error rate is 0 / 20 = 0%, so a threshold-only gate may say “pass.” But if the worker’s real error probability were 5%, the chance of seeing zero errors in the first 20 events would still be 0.95^20 ≈ 35.85%. The apparently clean run is weak evidence.

The release contract needs three outcomes: pass, fail, and inconclusive. Evaluate quality only after a minimum exposure appropriate to the failure mode—events, partitions, tenants, duration, load shape, or complete work units. Before that floor, wait. Foundation. Google’s SRE Workbook says a representative canary needs enough traffic and duration for the system to react negatively. Current mechanism. Argo Rollouts models an explicit Inconclusive state when neither success nor failure criteria are satisfied. Published practice, not new research. Netflix’s Kayenta compares baseline and canary metrics statistically; this lesson uses a much smaller binomial teaching calculation and does not reproduce Kayenta’s judge.



A synthetic worker:v2 canary handles Kafka replay events. Production normally allows at most a 1.5% error rate. The platform’s illustrative evidence floor is 200 events for this homogeneous test stream.

After 20 events, v2 has zero errors. A naive rule checks only error_rate <= 1.5% and returns PASS. The evidence-aware rule checks exposure first and returns INCONCLUSIVE. That is not a failure: the system keeps the small canary running instead of promoting or rolling it back.

At 200 events, v2 has accumulated 10 errors—5%. The same rule now returns FAIL and stops promotion. After a fix, worker:v2.1 handles 200 events with two errors—1%—and returns PASS. The number 200 is intentionally local to this toy; production teams should derive evidence floors from traffic diversity, effect size, risk, variance, and error-budget cost rather than copy it.



## Read the visual

The visual answers whether a clean rate has enough exposure behind it. Each block represents ten events on a fixed 0–200 scale. At 20 events, only two blocks are filled: the threshold-only gate passes 0%, but the evidence-aware gate stays INCONCLUSIVE and shows the 35.85% chance that a 5% defect would produce zero observed errors. At 200 events, v2 reveals 10 errors and fails; fixed v2.1 reaches the same floor with two errors and passes.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use an evidence floor when promotion depends on rare or delayed signals: Kafka deserialization errors, schema incompatibilities, Spark executor failures, tail latency, memory growth, tenant-specific access failures, or end-to-end batch completion.

**Practical example.** A new replay worker may process only easy events during its first minute. The release gate waits until the canary has covered enough events and time—or a complete long-running work unit—before treating a low error rate as a pass.

**How to decide.** Define the failure you need to detect, choose representative exposure dimensions, and make insufficient evidence return INCONCLUSIVE. Keep hard safety failures able to stop early. Prefer a simple, explainable floor first; adopt control-versus-canary statistical analysis when variance, baseline drift, or multiple metrics make fixed thresholds misleading.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
threshold=0.015; min_events=200; canary={'version':'v2','events':20,'errors':0}; observed_rate=canary['errors']/canary['events']; naive='PASS' if observed_rate<=threshold else 'FAIL'
hidden_defect_rate=0.05; zero_error_probability=(1-hidden_defect_rate)**canary['events']; evidence_gate='INCONCLUSIVE' if canary['events']<min_events else naive
canary.update(events=200,errors=10); mature_rate=canary['errors']/canary['events']; mature_bad='PASS' if mature_rate<=threshold else 'FAIL'
fixed={'version':'v2.1','events':200,'errors':2}; fixed_rate=fixed['errors']/fixed['events']; fixed_decision='PASS' if fixed['events']>=min_events and fixed_rate<=threshold else 'FAIL'; decision={'naive_at_20':naive,'evidence_at_20':evidence_gate,'zero_error_probability_pct':round(zero_error_probability*100,2),'v2_at_200':mature_bad,'v2_1_at_200':fixed_decision}
```

1. The threshold-only gate sees 0/20 and says PASS. It does not ask whether 20 events could reveal the target failure.

   Changed values: `{"threshold": 0.015, "min_events": 200, "canary": {"version": "v2", "events": 20, "errors": 0}, "observed_rate": 0.0, "naive": "PASS"}`

2. With a true 5% defect, zero errors in 20 events still occurs about 35.85% of the time. The evidence-aware gate waits.

   Changed values: `{"hidden_defect_rate": 0.05, "zero_error_probability": 0.3584859224085419, "evidence_gate": "INCONCLUSIVE"}`

3. After 200 events, ten errors expose a 5% rate. The same candidate now fails instead of being promoted from a quiet start.

   Changed values: `{"canary": {"version": "v2", "events": 200, "errors": 10}, "mature_rate": 0.05, "mature_bad": "FAIL"}`

4. The fixed candidate reaches the same exposure floor with a 1% error rate. It earns PASS under the local policy.

   Changed values: `{"fixed": {"version": "v2.1", "events": 200, "errors": 2}, "fixed_rate": 0.01, "fixed_decision": "PASS", "decision": {"naive_at_20": "PASS", "evidence_at_20": "INCONCLUSIVE", "zero_error_probability_pct": 35.85, "v2_at_200": "FAIL", "v2_1_at_200": "PASS"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs a deterministic binomial probability and two threshold decisions. It does not run Kafka, Argo Rollouts, Kayenta, EKS, a control cohort, or a statistical significance test, and 200 is not a universal sample-size recommendation.

## Explore (remaining exploration time)

Step through a clean but tiny sample, the hidden miss probability, a mature bad canary, and a mature fixed canary. Predict PASS, FAIL, or INCONCLUSIVE before revealing each state.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching model backed by the same fixed values used in the executed Python replay. It is not Argo Rollouts, Kayenta, Kafka, EKS, or a statistical canary service. Events are assumed independent and identically distributed, the illustrative hidden defect rate is fixed at 5%, and the 200-event floor is authored for this toy. Real traffic is correlated and heterogeneous; defects can depend on tenants, partitions, payloads, time, load, or long work-unit duration. Zero observed errors and a minimum count do not establish safety. A real canary should compare with a control, guard absolute SLOs, cover representative conditions, and include immediate abort criteria for severe failures.

## Quiz (4 minutes)

1. worker:v2 has 0 errors after only 20 events; the local floor is 200. What should the evidence-aware gate return?
   - INCONCLUSIVE and keep measuring
   - PASS because 0% is below 1.5%
   - FAIL because all small samples are bad

2. Why is 0/20 weak evidence against a 5% defect in this toy?
   - A 5% defect still has about a 35.85% chance of producing zero errors in 20 independent events
   - The error-rate threshold becomes 0% for small samples
   - Canaries cannot measure errors

3. Where does this 200-event rule stop being sufficient?
   - When traffic is correlated or unrepresentative, failures are delayed, or the chosen floor and metrics do not match the risk
   - Whenever a canary has more than one metric
   - Only when the observed rate is exactly 1.5%

4. Choose one canary metric in your platform. Define its immediate-abort condition, minimum exposure dimensions, pass threshold, and explicit inconclusive behavior.
5. Describe a release that could look clean only because traffic was quiet or unrepresentative. State what workload diversity, duration, or complete work unit must be observed before promotion.

<details><summary>Answer key — attempt first</summary>

1. INCONCLUSIVE and keep measuring. The observed rate is clean, but exposure is insufficient. Inconclusive preserves the distinction between no defect and no evidence.

2. A 5% defect still has about a 35.85% chance of producing zero errors in 20 independent events. The binomial no-error probability is 0.95^20. A quiet sample is plausible even when the candidate is bad.

3. When traffic is correlated or unrepresentative, failures are delayed, or the chosen floor and metrics do not match the risk. Evidence quality depends on the failure mechanism and traffic shape, not one universal event count.

</details>

## Sources

- [Google SRE Workbook: Canarying Releases](https://sre.google/workbook/canarying-releases/) — Foundation from the Google SRE Workbook, published in 2018; current primary page checked December 11, 2026. Says a representative canary needs enough traffic, duration, and workload diversity for negative behavior to appear.; checked 2026-12-11.
- [Argo Rollouts documentation: Analysis and Progressive Delivery](https://argo-rollouts.readthedocs.io/en/latest/features/analysis/) — Current official project documentation checked December 11, 2026. Documents Success, Failure, and Inconclusive outcomes when configured success and failure limits do not settle the analysis.; checked 2026-12-11.
- [Spinnaker Kayenta documentation: FAQ](https://github.com/spinnaker/kayenta/blob/master/docs/faq.md) — Current primary repository documentation checked December 11, 2026. States that the Netflix ACA judge transforms control and experiment metrics and applies a Mann-Whitney U test.; checked 2026-12-11.
- [Netflix Technology Blog: Automated Canary Analysis at Netflix with Kayenta](https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69) — Published primary engineering case study from 2018; checked December 11, 2026. Describes data validation, metric comparison, confidence-based classification, scoring, and explicit NODATA handling. This is historical published practice, not a new 2026 research result.; checked 2026-12-11.
