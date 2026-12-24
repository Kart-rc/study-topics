# Restart is not recovery—budget for the backlog to drain

Distinguished Engineer · Day91 · 15 minutes

Turn a streaming recovery promise into a measurable requirement for sustained end-to-end throughput.

## Recall (2 minutes)

<p><a href="../Day49/distinguished-engineer.html">Day49: Put things that change together behind one ownership boundary</a></p><p>Price and promotion change together in five of six releases. What does that suggest?</p><details><summary>Recall first, then reveal the refresher</summary><p>Test whether they belong in one cohesive capability boundary. Repeated co-change is evidence that the current boundary cuts through one unit of work.</p></details><p><a href="../Day51/distinguished-engineer.html">Day51: Start another initiative only when one leaves the system</a></p><p>Four initiatives occupy a four-item control. A fifth request arrives. What is the default?</p><details><summary>Recall first, then reveal the refresher</summary><p>Do not start it until capacity is freed or an explicit exception changes the system. A pull system starts work only when capacity is visible.</p></details>

## Understand (4 minutes)

A checkout lane closes for half an hour. When it reopens, the cashier serves customers just as quickly as new ones join. The lane is open, but the line never gets shorter. To clear it, the store has to serve new customers and make progress on the old line at the same time.

The same thing happens when a Kafka-to-Spark pipeline restarts behind live traffic. Net drain is successful end-to-end output per minute minus new input per minute. Use unique, usable output, not Spark task attempts. If net drain is zero, lag does not improve; if it is negative, lag grows. If positive and steady, divide the starting backlog by net drain to estimate time to catch up.

Give the restart and catch-up clocks different names. The example has a 60-minute target after restart; it does not promise 60 minutes from outage onset. If the business sets a deadline from outage onset, subtract the elapsed outage and restart time first. Then assign a joint recovery budget to the source, transform and sink owners. A restart alert can be green while the consumer's freshness target remains out of reach.

Foundation. Amazon's 2019 account explains how asynchronous queues hold work through outages but can delay useful recovery. Current guidance. Amazon MSK documents offset-lag metrics and conditions under which metrics are absent. Spark documents source intake limits and notes its Kafka source does not commit consumer offsets. Verify progress with the query's checkpoint/progress and the sink's usable output; do not treat missing consumer-group metrics as zero. This is applied operational judgment, not a release announcement or original research claim.



A synthetic settlements stream keeps accepting 600 events per minute through a 30-minute Spark outage. Assume no queue before the outage and no loss: 18,000 events are waiting at restart. At 600 usable events per minute, the line is unchanged. Scaling Spark to 1,200 alone leaves the sink capped at 750, so net drain is 150 and catch-up takes 120 minutes. To drain within 60 minutes, the whole path needs 600 + 18,000 ÷ 60 = 900 usable events/minute. With Spark at 1,200 and the sink at a measured 900, the toy meets the target exactly, without safety margin.

Before promising that target, run a bounded recovery drill at live arrival rates. Check partition skew, source retention and downstream pressure; verify the same business output as in steady state. Prefer an agreed stop threshold over turning up Spark and hoping the destination can absorb it.



## Read the visual

All three curves use the same axes (0–120 minutes, 0–18,000 events). The dashed line is the fixed 60-minute target after restart; the dot follows the selected minute. Only a zero backlog at the target meets the toy promise.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use it when a durable Kafka stream keeps accepting events while a transformation or destination goes unavailable and consumers need a firm catch-up target.

**Practical example.** Run a synthetic backlog through MSK → Spark on EKS → the settlement serving table. Ask source, compute and sink owners to measure actual output together, per critical partition, and verify a consumer-visible freshness probe at the agreed recovery point.

**How to decide.** Budget against measured sustainable output. If 900/min is too expensive or unsafe, negotiate more catch-up time, isolate recovery capacity, or agree which noncritical work may be paused. Retention protects replayability; it does not create drain capacity.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
ingress = 600
outage_minutes = 30
backlog = ingress * outage_minutes
target = 60
def remaining(transform, sink, minute):
    net = min(transform, sink) - ingress
    return max(0, backlog - net * minute)
restart_left = remaining(600, 750, target)
spark_only_left = remaining(1200, 750, target)
required_output = ingress + backlog / target
joint_left = remaining(1200, 900, target)
```

1. A 30-minute stop leaves 18,000 queued events. The 60-minute clock starts at restart.

   Changed values: `{"ingress": 600, "outage_minutes": 30, "backlog": 18000, "target": 60}`

2. Restarting at the live arrival rate leaves the full 18,000 at minute 60.

   Changed values: `{"restart_left": 18000}`

3. The sink limits progress to 750/min. After an hour, 9,000 events are still waiting.

   Changed values: `{"spark_only_left": 9000}`

4. The full path needs 900/min. Raising the sink to that sustainable rate clears the queue at minute 60.

   Changed values: `{"required_output": 900.0, "joint_left": 0}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This recorded Python execution checks the synthetic arithmetic for a constant arrival rate. It is not a Kafka, Spark, or sink benchmark.

## Explore (remaining exploration time)

Before selecting each configuration, predict how many events remain at minute 60. Then move the time slider to check the first zero crossing. Find the point where more Spark capacity buys no recovery improvement because the sink sets the rate.

Open distinguished-engineer.html for the executable model.

Model limits: This local JavaScript model and separately executed Python example use fixed rates and an effective capacity equal to the slower of transform and sink, with an unconstrained source during replay. They omit bursty arrivals, skew, retries, checkpoints, retention expiry, shared-resource contention, and downstream visibility delay. Rates are synthetic, not benchmarks. In production measure end-to-end verified progress and use a stressed-case margin; an exact match is not a safe guarantee.

## Quiz (4 minutes)

1. Spark can do 1,200/min, the sink does 750/min, and arrivals continue at 600/min. What is still waiting at minute 60?
   - 0 events because Spark exceeds the required 900/min
   - 9,000 events because only 150/min is available to drain
   - 18,000 events because the sink does not double ingress

2. Why track both restart and catch-up?
   - They describe different conditions: a running process and a consumer caught up with live data
   - They measure the same condition but need different dashboard colors
   - A running process makes lag trends irrelevant

3. The agreed 60 minutes starts at outage onset, and 30 minutes were already lost before restart. At the same backlog and arrival rate, what sustained usable output is needed?
   - 750/min, because only the sink matters
   - 900/min, because the clock resets after restart
   - 1,200/min, because 18,000 must drain in 30 minutes while arrivals continue

4. Pick one real stream and specify two separate promises: when processing must restart, and when a fresh validated output must reach consumers. Which teams own the rates and the recovery proof?
5. In a drill, broker offset lag falls but the consumer probe remains stale. What would you check at the source, checkpoint and sink before raising concurrency, and where would you stop the drill?

<details><summary>Answer key — attempt first</summary>

1. 9,000 events because only 150/min is available to drain. The effective output is the slower stage, 750/min. The 150/min of net drain removes 9,000 from the initial 18,000.

2. They describe different conditions: a running process and a consumer caught up with live data. The job can be healthy at 600/min while the old line never shrinks. Catch-up needs evidence beyond process status.

3. 1,200/min, because 18,000 must drain in 30 minutes while arrivals continue. The target clock does not reset; 600 extra/minute are needed for backlog, in addition to 600/minute live.

</details>

## Sources

- [Amazon Builders’ Library: Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/) — First-party account published December 5, 2019; redirected to AWS Builder Center; checked 2026-12-24.
- [Amazon MSK: Monitor consumer lags](https://docs.aws.amazon.com/msk/latest/developerguide/consumer-lag.html) — Living AWS guide; no publication date displayed. Documents group-lag statistics and absent metric conditions; checked 2026-12-24.
- [Apache Spark: Structured Streaming + Kafka Integration Guide](https://spark.apache.org/docs/latest/streaming/structured-streaming-kafka-integration.html) — Official living guide displayed as Spark 4.3.0 at check time; see maxOffsetsPerTrigger and enable.auto.commit caveat; checked 2026-12-24.
