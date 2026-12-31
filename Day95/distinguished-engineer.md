# Test the lineage test: can it catch a believable wrong edge?

Distinguished Engineer · Day95 · 15 minutes

Use deliberately wrong extractor variants to decide whether a pull-request check protects an incident responder's investigation.

## Recall (2 minutes)

<p><a href="../Day41/distinguished-engineer.html">Day41: Failover buys continuity; failback must reconcile the writes made while away</a></p><p>Recovery accepted 27 writes. Primary has not reverse-synced. Immediate cutback exposes what?</p><details><summary>Recall first, then reveal the refresher</summary><p>A 27-write gap. The original primary lacks recovery-period writes.</p></details><p><a href="../Day51/distinguished-engineer.html">Day51: Start another initiative only when one leaves the system</a></p><p>Four initiatives occupy a four-item control. A fifth request arrives. What is the default?</p><details><summary>Recall first, then reveal the refresher</summary><p>Do not start it until capacity is freed or an explicit exception changes the system. A pull system starts work only when capacity is visible.</p></details>

## Understand (4 minutes)

A mechanic checks that a package contains two spark plugs. The count is right, but one belongs to a different engine. A warehouse check needs to match the part numbers, not just count the parts.

A lineage test can fail the same way. It can verify an event has two edges without checking which source field influences an output or whether the relationship changes values directly or merely filters rows. Mutation testing deliberately inserts faults and asks whether tests catch them. If a wrong program still passes, that fault survives. Start with an independently written expectation, not an output copied from the extractor under test.

Foundation: mutation testing changes behavior to assess the ability of checks to detect faults. This lesson uses three hand-written behavior variants, not a mutation framework. Current documentation: OpenLineage distinguishes direct and indirect column dependencies; the example below uses its terminology but simplifies dataset-level filter representation. No new release or research result is claimed.



A synthetic Spark job reads Kafka-staged payments and publishes net. Its input amount contributes to net.amount_cents; payments.status determines which rows are included. An incident responder investigating missing settlements needs the second relationship, not just the first. The known SQL intent is SELECT amount_cents FROM payments WHERE status = 'SETTLED' (illustrative, not executed).

Try three deliberately incorrect extractor variants: change the amount source to fees, drop the status filter edge, or call the status relationship direct. The count check catches only the missing edge. Comparing normalized edge triples against the independently authored expectation catches all three. The correct baseline still passes, so the stronger check does not simply reject everything.

Decision to demonstrate: make this narrow check a pull-request gate for changes to field mapping. Pair with a responder to choose the wrong answers that would send them to the wrong upstream owner. Track targeted faults detected and whether a second maintainer can explain or extend the fixture, rather than claiming the suite proves the entire graph.



## Read the visual

The two columns compare the independently defined edge list with the toy extractor's output. A wrong input or kind leaves the row count unchanged; the normalized comparison checks the identity and type of each edge.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Add a fault-detection check when a golden lineage fixture passes but could accept a wrong parent column, missing filter or incorrect relationship kind.

**Practical example.** For the synthetic reliability/RCA capstone, use the same amount-and-status fixture to demonstrate which upstream field or filter the operator should inspect. This is a reuse of today's exercise, not a separate assignment.

**How to decide.** Keep the versioned golden expectation at the operator's semantic boundary. Prefer a few high-consequence faults before expanding to a generated mutation suite, and avoid asserting irrelevant serialization order.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
expected = [('payments.amount_cents','net.amount_cents','DIRECT'),
            ('payments.status','net','INDIRECT/FILTER')]
def extract(mode):
    value = ('payments.fee_cents' if mode == 'wrong_source'
             else 'payments.amount_cents', 'net.amount_cents', 'DIRECT')
    if mode == 'drop_filter':
        return [value]
    kind = 'DIRECT' if mode == 'wrong_kind' else 'INDIRECT/FILTER'
    return [value, ('payments.status', 'net', kind)]
baseline = extract('normal')
modes = ['wrong_source','drop_filter','wrong_kind']
variants = {mode:extract(mode) for mode in modes}
count_caught = [mode for mode,edges in variants.items() if len(edges) != len(expected)]
exact_caught = [mode for mode,edges in variants.items() if sorted(edges) != sorted(expected)]
baseline_ok = sorted(baseline) == sorted(expected)
```

1. The correct extractor produces the two independently specified relationships.

   Changed values: `{"expected": [["payments.amount_cents", "net.amount_cents", "DIRECT"], ["payments.status", "net", "INDIRECT/FILTER"]], "baseline": [["payments.amount_cents", "net.amount_cents", "DIRECT"], ["payments.status", "net", "INDIRECT/FILTER"]]}`

2. Counting catches the missing filter edge, but equal counts hide two wrong relationships.

   Changed values: `{"modes": ["wrong_source", "drop_filter", "wrong_kind"], "variants": {"wrong_source": [["payments.fee_cents", "net.amount_cents", "DIRECT"], ["payments.status", "net", "INDIRECT/FILTER"]], "drop_filter": [["payments.amount_cents", "net.amount_cents", "DIRECT"]], "wrong_kind": [["payments.amount_cents", "net.amount_cents", "DIRECT"], ["payments.status", "net", "DIRECT"]]}, "count_caught": ["drop_filter"]}`

3. Comparing order-independent triples catches all three and still accepts the correct baseline.

   Changed values: `{"exact_caught": ["wrong_source", "drop_filter", "wrong_kind"], "baseline_ok": true}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: Executed Python verifies the local fixture and comparison, not a real extractor or the correctness of an independently deployed pipeline.

## Explore (remaining exploration time)

Pick the wrong input field and predict whether two edges still pass. Switch to normalized triples, then try the missing filter and misclassified relationship. End on the correct extractor to check that both gates accept healthy output.

Open distinguished-engineer.html for the executable model.

Model limits: The browser executes local JavaScript; the Python decision trace was executed separately and is replayed, not run by the browser. No Spark, Kafka, OpenLineage or mutation tool was executed. The fixtures are synthetic and omit aliases, nested fields, branching, namespace resolution and equivalent changes. A result of three caught faults is only for these three variants, not a coverage or reliability estimate.

## Quiz (4 minutes)

1. The extractor replaces amount_cents with fee_cents and still returns two edges. Which check detects it?
   - Count only
   - Normalized edge triples
   - Neither, because both inputs are numeric

2. Why keep the baseline test when introducing deliberately wrong variants?
   - It proves every real workload is covered
   - It substitutes for review by a responder
   - It verifies that healthy output still passes and the stronger check is not an unconditional reject

3. All three variants are caught. What can you report?
   - These three faults were caught; other cases still need evidence
   - End-to-end production lineage is correct
   - There is no need to test extraction for new SQL operators

4. Which believable wrong edge would change the responder's next action? State the expected triple and what the gate should reject.
5. Which existing maintainer would own the golden expectation, and what evidence would make them comfortable extending the check?

<details><summary>Answer key — attempt first</summary>

1. Normalized edge triples. A correct count says nothing about which source field was returned.

2. It verifies that healthy output still passes and the stronger check is not an unconditional reject. A useful test distinguishes the correct output from plausible incorrect outputs.

3. These three faults were caught; other cases still need evidence. Fault detection is bounded by the fixture, the test oracle and which faults were introduced.

</details>

## Sources

- [Stryker Mutator: What is mutation testing?](https://stryker-mutator.io/docs/) — Primary tool documentation; mutation-testing foundation, publication date not stated; checked 2026-12-31.
- [OpenLineage: Column Level Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) — Primary specification displayed as v1.56.0; direct/indirect dependency terminology; checked 2026-12-31.
