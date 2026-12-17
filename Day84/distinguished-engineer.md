# Unit cost needs a value denominator—not a smaller cloud bill

Distinguished Engineer · Day84 · 15 minutes

Judge platform efficiency by the cost of a successful unit of value, then use attributable cost data to find the controllable waste behind that number.

## Recall (2 minutes)

<p><a href="../Day47/distinguished-engineer.html">Day47: Shorten the longest dependency chain—not the pile of parallel work</a></p><p>Core chain is 12 days and dashboard path is 6. Saving two dashboard days changes launch to?</p><details><summary>Recall first, then reveal the refresher</summary><p>Still day 12. The 12-day dependency chain still controls the finish.</p></details><p><a href="../Day48/distinguished-engineer.html">Day48: Measure decision wait separately from engineering work</a></p><p>Why measure decision wait separately?</p><details><summary>Recall first, then reveal the refresher</summary><p>It identifies a governance queue that more implementers may not change. Separate components make the actual delay visible.</p></details>

## Understand (4 minutes)

A delivery company can cut fuel spending by leaving half its packages at the depot. The fuel bill is lower, but the service is worse. A data platform can make the same mistake when it celebrates a lower AWS bill without asking how much useful work completed.

A unit cost divides an agreed cost numerator by a stable value denominator. For a Spark platform, “dollars per input terabyte” measures resource efficiency. “Dollars per successful, SLA-compliant terabyte” is closer to delivered value because failed and late processing does not inflate the denominator. A business unit—such as cost per settled account or accepted risk decision—can be stronger still when the platform can join it reliably.

The denominator changes behavior. If retries scan the same input three times, input terabytes make activity look productive. Successful output makes retry waste visible. The numerator needs equal care: choose billed, effective, or allocated cost deliberately; retain an unallocated bucket; and publish the split method. Never force every shared dollar onto a team merely to make the allocation total look complete.

Foundation. The FinOps unit-economics capability distinguishes resource-efficiency metrics from business-value metrics. New development. FOCUS 1.5 was ratified on December 3, 2026 and publicly announced on December 10. It adds requester-attribution fields and AllocatedServiceName, which can improve attribution as providers adopt the specification. It does not supply your business-value denominator, and a requester is not always the beneficiary. Architecture claim. A Distinguished Engineer should make the numerator, denominator, attribution method, data quality, and decision the metric is allowed to drive explicit before using it for targets or chargeback.



A synthetic shared Spark platform starts at $120,000 per month. It accepts 12,000 TB and delivers 10,800 successful, SLA-compliant TB. The bill is $10.00 per input TB and $11.11 per successful TB.

After an apparent optimization, the bill falls to $105,000, a 12.5% reduction. Input remains 12,000 TB, so cost per input TB improves to $8.75. But repeated failures reduce successful output to 8,000 TB. Cost per successful TB rises to $13.13, 18.1% worse than the baseline.

An attributable view splits the $105,000 into $72,000 productive processing, $18,000 failed retries, and $15,000 shared/idle cost. A modeled intervention reduces retry waste to $4,000 and recovers output to 10,000 successful TB. At $91,000, the modeled unit cost becomes $9.10. That is a hypothesis to test, not a forecast guarantee. The decision trace says what evidence would make the investment rational; it does not prove the intervention will deliver those values.



## Read the visual

The visual answers why a smaller bill can mean worse platform value. Every cost bar uses the same $0–$120k scale. The bill view shows $105k below the $120k baseline. Revealing successful output shows 8k TB below 10.8k, which changes unit cost from $11.11 to $13.13. The attribution view splits the current $105k into productive, failed-retry, and shared/idle segments, then labels the $91k/$10k-output intervention as modeled rather than observed.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use unit economics when total platform spend moves in a different direction from reliability, throughput, customer activity, or business value—or when teams need a shared basis for placement and optimization decisions.

**Practical example.** Join AWS CUR 2.0 or FOCUS-conformant effective/allocated cost with Spark job outcomes: successful SLA-compliant bytes, accepted records, or completed business transactions. Keep failed scans and shared capacity visible instead of burying them inside raw input volume.

**How to decide.** Choose one technical efficiency unit and one value-oriented unit. Define inclusion rules, time window, attribution method, late corrections, and an unallocated category. Use showback to validate the measure before chargeback. If workload complexity varies materially, use weighted units or separate cohorts rather than pretending every terabyte costs the same to serve.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
baseline={'cost_k':120,'input_k_tb':12,'successful_k_tb':10.8}; baseline['per_input']=round(baseline['cost_k']/baseline['input_k_tb'],2); baseline['per_success']=round(baseline['cost_k']/baseline['successful_k_tb'],2)
current={'cost_k':105,'input_k_tb':12,'successful_k_tb':8}; current['bill_change_pct']=round((current['cost_k']/baseline['cost_k']-1)*100,1); current['per_input']=round(current['cost_k']/current['input_k_tb'],2)
current['per_success']=int((current['cost_k']/current['successful_k_tb'])*100+0.5)/100; current['success_unit_change_pct']=round(((current['cost_k']/current['successful_k_tb'])/(baseline['cost_k']/baseline['successful_k_tb'])-1)*100,1)
allocation={'productive_k':72,'failed_retry_k':18,'shared_idle_k':15}; modeled={'cost_k':72+4+15,'successful_k_tb':10}; modeled['per_success']=round(modeled['cost_k']/modeled['successful_k_tb'],2); decision={'baseline':baseline,'current':current,'allocation':allocation,'modeled_fix':modeled,'claim':'test_retry_waste_hypothesis'}
```

1. The baseline costs $10.00 per input TB and $11.11 per successful TB.

   Changed values: `{"baseline": {"cost_k": 120, "input_k_tb": 12, "successful_k_tb": 10.8, "per_input": 10.0, "per_success": 11.11}}`

2. The bill falls 12.5% and the input-based unit improves to $8.75.

   Changed values: `{"current": {"cost_k": 105, "input_k_tb": 12, "successful_k_tb": 8, "bill_change_pct": -12.5, "per_input": 8.75}}`

3. Using successful output reverses the conclusion: $13.13 per successful TB is 18.1% worse.

   Changed values: `{"current": {"cost_k": 105, "input_k_tb": 12, "successful_k_tb": 8, "bill_change_pct": -12.5, "per_input": 8.75, "per_success": 13.13, "success_unit_change_pct": 18.1}}`

4. Attribution identifies retry waste; the $9.10 modeled result is a testable hypothesis, not a guarantee.

   Changed values: `{"allocation": {"productive_k": 72, "failed_retry_k": 18, "shared_idle_k": 15}, "modeled": {"cost_k": 91, "successful_k_tb": 10, "per_success": 9.1}, "decision": {"baseline": {"cost_k": 120, "input_k_tb": 12, "successful_k_tb": 10.8, "per_input": 10.0, "per_success": 11.11}, "current": {"cost_k": 105, "input_k_tb": 12, "successful_k_tb": 8, "bill_change_pct": -12.5, "per_input": 8.75, "per_success": 13.13, "success_unit_change_pct": 18.1}, "allocation": {"productive_k": 72, "failed_retry_k": 18, "shared_idle_k": 15}, "modeled_fix": {"cost_k": 91, "successful_k_tb": 10, "per_success": 9.1}, "claim": "test_retry_waste_hypothesis"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs arithmetic over one authored monthly scenario. It does not query billing or telemetry systems, validate allocation quality, or forecast the intervention.

## Explore (remaining exploration time)

Move from the attractive $105k bill to input-TB and successful-TB denominators, then reveal the retry/shared split and a modeled intervention. Predict which metric reverses the apparent conclusion.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed monthly values as the executed Python replay. It does not query AWS CUR, a FOCUS dataset, Spark telemetry, finance records, or business outcomes. The modeled retry intervention is not a forecast. Terabytes are not interchangeable across joins, skew, latency tiers, regions, quality checks, or regulatory controls. Allocation can move cost between teams without reducing it, requester identity may represent a gateway rather than the beneficiary, and unit cost can improve while absolute capacity, resilience, quality, or customer value deteriorates.

## Quiz (4 minutes)

1. The bill falls from $120k to $105k, but successful output falls from 10.8k to 8k TB. What happened to cost per successful TB?
   - It rises from about $11.11 to $13.13, so value efficiency worsens
   - It falls to $8.75 because input stayed constant
   - It cannot exceed the total bill percentage

2. Why should FOCUS 1.5 requester identity not automatically become the chargeback owner?
   - A gateway, service account, or agent can make a request for a different beneficiary
   - Requester fields are always random
   - FOCUS forbids allocated costs

3. When is successful terabytes a dangerous denominator?
   - When workload complexity, quality, latency, or business value differs enough that one TB is not comparable across cohorts
   - Whenever AWS CUR is enabled
   - Only when total cost increases

4. Define one technical unit and one value unit for your data platform. Write the numerator, denominator, inclusion rules, time window, and the decision each metric is allowed to drive.
5. Sketch the reconciliation from shared platform cost to team or service allocations. Preserve an unallocated bucket, name the allocation method, and identify one case where requester identity differs from the beneficiary.

<details><summary>Answer key — attempt first</summary>

1. It rises from about $11.11 to $13.13, so value efficiency worsens. The relevant division is cost by successful output. The denominator shrank faster than the numerator.

2. A gateway, service account, or agent can make a request for a different beneficiary. Requester attribution improves evidence, but the technical caller and the team or customer receiving value can differ.

3. When workload complexity, quality, latency, or business value differs enough that one TB is not comparable across cohorts. A stable unit must represent comparable work. Use weighted units, cohorts, or a closer business outcome when terabytes hide material differences.

</details>

## Sources

- [FinOps Framework: Unit Economics capability](https://www.finops.org/framework/capabilities/unit-economics/) — Current FinOps Foundation primary framework guidance checked December 17, 2026. It distinguishes resource-efficiency unit metrics from business unit metrics and ties technology spend to value measurements.; checked 2026-12-17.
- [FOCUS 1.5 release scope](https://focus.finops.org/focus-1-5-release-scope/) — FOCUS Working Group primary release guidance published December 10, 2026 and checked December 17, 2026. Version 1.5 was ratified December 3 and adds requester attribution, Allocated Service Name, AI billing fields, and a preview SKU Price dataset.; checked 2026-12-17.
- [FOCUS 1.5: Data Generator-Calculated Split Cost Allocation Handling](https://focus.finops.org/docs/specification/v1-5/attributes/data-generator-calculated-split-cost-allocation-handling/) — FOCUS 1.5 normative specification checked December 17, 2026. Allocated summable metrics must reconcile to the origin charge, and the allocation method must be documented.; checked 2026-12-17.
- [FOCUS 1.5: Cost and Usage dataset](https://focus.finops.org/docs/specification/v1-5/datasets/cost-and-usage/) — FOCUS 1.5 normative specification checked December 17, 2026. Defines cost/usage dimensions and metrics, including conditional requester and allocated-service fields.; checked 2026-12-17.
- [AWS Well-Architected: Configure detailed cost information sources](https://docs.aws.amazon.com/wellarchitected/latest/framework/fnd06-bp01.html) — Current AWS primary guidance checked December 17, 2026. Recommends granular cost data, resource IDs and tags, CUR 2.0, and split cost allocation data for container workloads.; checked 2026-12-17.
