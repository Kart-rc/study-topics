# A lineage pilot is done when an operator can answer the incident question

Distinguished Engineer · Day94 · 15 minutes

Use one synthetic run to verify that the intended lineage survives transport and is usable by the person handling an incident.

## Recall (2 minutes)

<p><a href="../Day52/distinguished-engineer.html">Day52: A migration ends when the old path is unused—not when the new path launches</a></p><p>The new platform serves 96% of workflows. What remains unproven?</p><details><summary>Recall first, then reveal the refresher</summary><p>That every remaining caller is migrated, intentionally retained, or retired. Adoption and source retirement require evidence beyond target launch.</p></details><p><a href="../Day25/distinguished-engineer.html">Day25: A 99.9% service cannot make a 99.9% chain</a></p><p>Three independent required services are each 99.95% available. Is the path exactly 99.95%?</p><details><summary>Recall first, then reveal the refresher</summary><p>No; required probabilities compound. All required steps must succeed, so the path estimate is the product.</p></details>

## Understand (4 minutes)

A repair shop sends you a message saying your car is ready. If it goes to the wrong customer, the shop's outbox still shows success. What matters is that you can retrieve the right message for your car before you need to leave.

Lineage has the same trap. A pipeline can finish and emit an event that never arrives, is indexed under the wrong name, or isn't visible to the responder. Forward-deployed judgment: start with the user's next decision, then trace backward to the smallest slice that lets them make it. Here the responder needs to distinguish a bad input field from a missing metadata path; an edge identifies an input that influenced an output, not a proven root cause.

Record the expected run and field relationship independently of the graph. Compare the observed key, edge and time at the endpoint the on-call user actually uses, under that user's role. Preserve separate evidence for emission, receipt and user-visible readback. A correct graph from yesterday cannot pass today's check.

Foundation/current specification. OpenLineage's run-cycle documentation describes states and how events for one run share a run ID; a job retry uses a new ID. Its column-lineage facet can describe an input field's influence. The documented Spark HTTP transport sends events to an endpoint; it does not make a transport response proof of a useful readback. These are established mechanisms, not a new release or research claim. The acceptance rule below is an original teaching design.



An on-call analyst sees a wrong value in settlements.net_cents. For one synthetic Spark job reading staged Kafka input, the fixture expects payments.amount_cents → settlements.net_cents for the current run, labeled run-42. The user sets a toy five-minute readback deadline after completion. At minute two the emitter reports success and the collector acknowledges the event. An endpoint returning only run-41 must still fail the acceptance check. Correct the lookup or indexing association, then query again: run-42 with the expected edge at minute three passes; at minute seven it misses the deadline.

Decision to demonstrate: choose one consumer-visible acceptance test before expanding instrumentation to more jobs. Review its first failure with an operator. Compare time to identify a credible upstream candidate and note whether the operator used the lineage path unaided. Those are pilot outcome measures, not results established by this lesson.



## Read the visual

Three numbered checkpoints follow the same run from Spark to collector to readback. The text labels identify the first broken contract; the warning highlight supports rather than replaces the labels.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this when a lineage POC emits events but an analyst still cannot answer a real incident question from the operational UI or API.

**Practical example.** Pair with an on-call user on one Spark-on-AWS job. Capture one synthetic execution ID, expected field edge, collector receipt and timed readback using their permissions. Bridge to the synthetic data reliability/RCA capstone: use this same evidence record to show which upstream field the responder would inspect next.

**How to decide.** Expand beyond this slice only once the user can make the intended decision with evidence. Keep emitter, collector/index and operator owners distinct; assign the first unresolved checkpoint rather than buying broader coverage by default.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
expected = ('run-42', 'payments.amount_cents → settlements.net_cents')
deadline = 5
def gate(received, run, edge, minute):
    if not received: return 'Receipt missing'
    if run != expected[0]: return 'Wrong run'
    if edge != expected[1]: return 'Wrong edge'
    return 'Late readback' if minute > deadline else 'Ready for operator'
stale = gate(True, 'run-41', expected[1], 2)
lost = gate(False, None, None, None)
wrong = gate(True, 'run-42', 'payments.fee_cents → settlements.net_cents', 3)
late = gate(True, *expected, 7)
fixed = gate(True, *expected, 3)
```

1. Define the operator's acceptance result independently of the observed pipeline.

   Changed values: `{"expected": ["run-42", "payments.amount_cents → settlements.net_cents"], "deadline": 5}`

2. A good-looking edge for the wrong run fails. Missing receipt is a separate diagnostic.

   Changed values: `{"stale": "Wrong run", "lost": "Receipt missing"}`

3. Neither a fast wrong edge nor a late correct readback meets the operator's requirement.

   Changed values: `{"wrong": "Wrong edge", "late": "Late readback"}`

4. Correct run, expected edge and timely readback all agree for this fixture.

   Changed values: `{"fixed": "Ready for operator"}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This trace executes the decision function only. It does not open a network connection or inspect any catalog or production evidence.

## Explore (remaining exploration time)

Predict where each scenario first fails. Compare the stale and corrected cases: the collector receipt stays the same, while only one readback answers the operator's question. Try a valid but late result before choosing the fix.

Open distinguished-engineer.html for the executable model.

Model limits: The browser executes local JavaScript and replays separately run Python snapshots. No Spark, Kafka, OpenLineage, AWS or external UI was exercised. The toy assumes an independent expected edge and an observable receipt, abstracts the indexing path and role configuration, and uses short display labels rather than real UUIDs. A matching edge does not establish causation or broad lineage coverage. Real timeouts, retries, out-of-order events and clock skew require separate checks.

## Quiz (4 minutes)

1. The collector acknowledges run-42; the endpoint shows the expected edge for run-41. What do you report?
   - Pass: edge and receipt are present
   - Fail the readback: the returned evidence belongs to another run
   - Fail Spark execution: the upstream job necessarily crashed

2. Why retrieve the edge with the responder's role?
   - It exercises the consumer's actual visibility and authorization boundary
   - It proves the edge is causally responsible
   - Operator permissions automatically extend telemetry coverage

3. Which evidence would justify expanding the pilot?
   - More emitted events, even if the responder still uses ad hoc logs
   - One matching edge, without a user check
   - A representative run plus an operator making the intended upstream investigation decision within an agreed time

4. Name one on-call question in the synthetic RCA capstone. What exact run, field relationship, time limit and role would you agree on with its consumer?
5. Which checkpoint would you own hands-on, and what before/after evidence would persuade the next team to adopt it?

<details><summary>Answer key — attempt first</summary>

1. Fail the readback: the returned evidence belongs to another run. A receipt is not a successful lookup. Investigate run identity and indexing before concluding anything about Spark execution.

2. It exercises the consumer's actual visibility and authorization boundary. Admin visibility does not demonstrate that the incident responder can use the evidence. This check does not establish causation.

3. A representative run plus an operator making the intended upstream investigation decision within an agreed time. Instrumented coverage and user adoption are distinct. The pilot also needs evidence that a responder can use the slice.

</details>

## Sources

- [OpenLineage: The Run Cycle](https://openlineage.io/docs/spec/run-cycle/) — Primary specification displayed as v1.56.0; run lifecycle and identity; checked 2026-12-29.
- [OpenLineage: Column Level Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) — Primary specification displayed as v1.56.0; field relationships; checked 2026-12-29.
- [OpenLineage: Spark Transport](https://openlineage.io/docs/integrations/spark/configuration/transport/) — Official documentation displayed as v1.56.0; HTTP transport behavior; checked 2026-12-29.
