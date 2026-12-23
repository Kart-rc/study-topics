# A green batch job is not an on-time delivery—measure at the consumer deadline

Distinguished Engineer · Day90 · 15 minutes

Set a reliability promise that counts missing outputs and separates late recovery from on-time delivery.

## Recall (2 minutes)

<p><a href="../Day39/distinguished-engineer.html">Day39: A game day needs a measurable hypothesis and a stop condition</a></p><p>Success falls to 97.8% and the stop threshold is 98%. What next?</p><details><summary>Recall first, then reveal the refresher</summary><p>Terminate the fault and restore the system. A stop condition is a guardrail, not a suggestion.</p></details><p><a href="../Day46/distinguished-engineer.html">Day46: Scaling lead time spends headroom before new capacity arrives</a></p><p>Capacity is 1,000 rps, growth 70 rps/min, and lead time four minutes. What is the latest deterministic trigger?</p><details><summary>Recall first, then reveal the refresher</summary><p>720 rps. Reserve 70×4=280 rps of headroom: 1,000−280=720.</p></details>

## Understand (4 minutes)

Three bakeries promise bread to a school kitchen before lunch. Two bakeries finish their orders; the third never opens. Every completed work ticket can be green while the kitchen is still a delivery short. Bread arriving after lunch fills the shelf, but it can't make lunch on time.

Apply that distinction to a batch platform. A job-success metric asks whether work that started finished. A consumer delivery indicator asks whether each promised output could actually be read and passed the agreed checks by its deadline. Write down the expected outputs independently of job telemetry. Otherwise an output that never launches can disappear from both the numerator and denominator.

For one reporting window, define the promise as an expected set of region/date slices, an explicit cutoff, and evidence at the consumer endpoint. Freeze eligibility before the cutoff. Compare each slice's first validated read with the cutoff. Record a miss when the cutoff passes without evidence; store the later repair timestamp separately. Change due dates only through the consumer agreement, not by silently reclassifying late slices. Keep per-job signals for diagnosis, not as a substitute for the consumer measure.

Foundation. Google's 2018 SRE Workbook distinguishes end-to-end delivery from component health and treats freshness and correctness separately. This is a deeper installment of the Day1 SLO idea, focused on a fixed business cutoff and silent non-starts. Current guidance. AWS's Data Analytics Lens starts with stakeholder requirements, and Glue documents a column-age check. That check can help validate present data; by itself it does not enumerate missing deliveries. Research status. This lesson applies established practices to an original example; it is not a new research or product-release claim.



A reporting desk needs validated settlement slices for North, South and West by minute 10 of a synthetic 20-minute watch window. A read of the correct region and business date through the reporting service is the finish line; a Spark write alone is not. North is visible at minute 6 and South at 8. On a normal day West is visible at 7: 3 of 3 promised slices are on time.

One day West never starts. The job dashboard records 2 successes for 2 starts, but the consumer receives only 2 of 3 on time. A retry at minute 14 means the desk can now read all three, but still missed West at minute 10. If an independent expected-slice check detects the gap early enough for a retry to publish by minute 9, all 3 of 3 are on time in that alternative run. A second retry won't add another expected slice.



## Read the visual

Each region has the same minute-0-to-20 axis. The fixed dashed line is the consumer cutoff at minute 10. A dot marks the first validated read. A missing dot remains in the denominator; a dot past the line indicates recovery without on-time success.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this when finance close, settlement, a regulatory extract, or a production feature refresh has a hard consumer cutoff and a job can be skipped, stale, incomplete, or unreadable.

**Practical example.** For Kafka → Spark on EKS → a governed serving table, have the consumer and producer agree the region/date manifest. At the serving endpoint, check the promised slice under the consumer's role and reconcile it with the agreed completeness evidence. Use Kafka offsets and Spark run IDs only to diagnose gaps.

**How to decide.** Start with one critical report. Have the consumer owner sign off on the cutoff and fallback, the producer own the trigger and retries, and the platform monitor publish misses by expected slice. Review misses weekly with both owners. If no fixed business cutoff exists, measure freshness against a rolling age threshold instead.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
expected = ("North", "South", "West")
cutoff = 10
visible = {"North": 6, "South": 8, "West": 7}
def on_time(visible):
    return [r for r in expected if r in visible and visible[r] <= cutoff]
ready = on_time(visible)
del visible["West"]
ready = on_time(visible)
visible["West"] = 14
ready = on_time(visible)
visible["West"] = 9
ready = on_time(visible)
```

1. All three expected batches are readable before minute 10. The consumer has 3/3 on-time deliveries.

   Changed values: `{"expected": ["North", "South", "West"], "cutoff": 10, "visible": {"North": 6, "South": 8, "West": 7}, "ready": ["North", "South", "West"]}`

2. West never started. Both started jobs succeeded, but only 2/3 promised deliveries were on time.

   Changed values: `{"visible": {"North": 6, "South": 8}, "ready": ["North", "South"]}`

3. A late retry makes West readable at minute 14. Availability recovers; the historical on-time count stays 2/3.

   Changed values: `{"visible": {"North": 6, "South": 8, "West": 14}}`

4. In a separate replay of the day, early detection starts recovery in time. West arrives at minute 9 and the count becomes 3/3.

   Changed values: `{"visible": {"North": 6, "South": 8, "West": 9}, "ready": ["North", "South", "West"]}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: Python evaluated four synthetic snapshots. This replay verifies simple time and membership comparisons, not any vendor scheduler, version visibility, timestamp quality, or completeness rule.

## Explore (remaining exploration time)

Move through the four scenarios. Before changing each view, predict the job-success count and the consumer delivery count. Compare minute 14 to minute 9. Which timestamp changed, and which historical decision must stay unchanged after a late repair?

Open distinguished-engineer.html for the executable model.

Model limits: The lab is local JavaScript; it does not call AWS, Kafka, Spark or a warehouse. The same synthetic values are used in the separately executed Python replay. Every started run in the lab succeeds; missing West represents a non-start, not a failed start. One timestamp stands for a validated read. A real service must establish business calendar and time zone, handle DST, clock skew and retries, preserve historical measurement, and choose tests for semantic validity, partial delivery and consumer access. Lack of telemetry at the cutoff should be investigated separately from a confirmed missing result; never silently count it as good.

## Quiz (4 minutes)

1. West never starts and North/South both succeed before minute 10. What should the desk see?
   - 2/2 on-time: only started jobs are eligible
   - 2/3 on-time: West was still promised
   - 3/3 on-time: no job failed

2. West becomes readable at minute 14. How should a weekly review record that delivery?
   - As an on-time success because the table is now complete
   - Remove West because it required a retry
   - Keep the minute-10 miss and record the minute-14 repair separately

3. All slices were written by minute 9, but West contains yesterday's business date. What evidence would prevent a false pass?
   - A validated consumer read of the expected business date and region before cutoff
   - A newer object modification timestamp alone
   - One more check of the Spark success flag

4. Pick one report with a hard deadline. Name the expected units, calendar and cutoff, evidence location, validation check, and owners. Explain which step warns before the deadline.
5. A cutoff probe loses connectivity for 15 minutes. How will you report the unknown interval without either claiming delivery or confusing a telemetry outage with proven data loss?

<details><summary>Answer key — attempt first</summary>

1. 2/3 on-time: West was still promised. West was promised whether or not it launched. A started-job denominator and the absence of errors cannot establish consumer delivery.

2. Keep the minute-10 miss and record the minute-14 repair separately. Current availability is useful, but it can't move the past deadline. Removing retries or turning late repairs into on-time results erases the business miss.

3. A validated consumer read of the expected business date and region before cutoff. The check must match the promised region/date and consumer surface. A file timestamp or successful Spark run can be new while the payload is stale.

</details>

## Sources

- [Google, The Site Reliability Workbook: Data Processing Pipelines](https://sre.google/workbook/data-processing/) — 2018 first-party foundation: section on end-to-end measurement, freshness, and correctness; checked 2026-12-23.
- [AWS Well-Architected Data Analytics Lens: Performance efficiency](https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/performance-efficiency.html) — Living AWS guidance; no page publication date shown. Stakeholder requirements precede compute choices; checked 2026-12-23.
- [AWS Glue: DataFreshness rule](https://docs.aws.amazon.com/glue/latest/dg/dqdl-rule-types-DataFreshness.html) — Living AWS reference; no page publication date shown. Documents a date-column age check, not detection of unobserved delivery units; checked 2026-12-23.
