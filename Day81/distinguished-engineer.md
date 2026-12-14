# An audit event is not proof of effect—join intent to observed state

Distinguished Engineer · Day81 · 15 minutes

Design an evidence chain that links who requested a platform change, what the API accepted, which desired-state generation reconciled, and what the data plane actually reports.

## Recall (2 minutes)

<p><a href="../Day35/distinguished-engineer.html">Day35: An ADR is evidence, not a forever rule</a></p><p>A recorded capacity assumption becomes false. First response?</p><details><summary>Recall first, then reveal the refresher</summary><p>Reopen the decision with current evidence. The changed context is decision input.</p></details><p><a href="../Day42/distinguished-engineer.html">Day42: A post-incident action should remove a condition, not repeat a warning</a></p><p>A deterministic contract can detect a missing row policy. Strongest direct action?</p><details><summary>Recall first, then reveal the refresher</summary><p>Block publication when the policy is absent. The gate acts at the failure boundary before exposure.</p></details>

## Understand (4 minutes)

A restaurant receipt proves that the cashier accepted an order. It does not prove that the kitchen cooked it or that the diner received it. An API audit event has the same boundary.

Imagine a platform operator changes a Kafka topic's retention from seven days to one day through a Kubernetes custom resource. The Kubernetes audit record can identify the caller, verb, resource, request, response status, and a unique auditID. That is strong evidence of identity, intent, and API decision. It is not evidence that the controller reconciled the new generation or that the broker now reports one-day retention.

Make auditability a cross-layer contract: identity → intent → decision → reconciliation → effect. Use stable keys, not timestamps alone. In this synthetic example, the API response carries resource UID topic-17 and generation 12; the controller condition reports observedGeneration=12; and a broker readback reports retention.ms=86400000 with operation op-42. Those links turn disconnected records into attributable evidence.

Foundation. Kubernetes auditing records security-relevant API activity and its stages. Kubernetes conditions define observedGeneration as the generation on which a condition was based. AWS CloudTrail similarly separates the event identity, requested API action, and request ID. Architecture claim. None of those fields automatically proves an external data-plane effect. A platform contract must propagate or reconstruct the missing links and define what observation counts as effect.



At 10:02:11, synthetic operator alice patches KafkaTopic/orders from seven-day retention to one day. The API returns success and generation 12. A second automation request arrives 400 milliseconds later, so a timestamp-only join can attach the wrong actor to the controller event.

The audit-only view answers “who asked, for what, and what did the API return?” It cannot answer “what is live?” The status-only view answers that generation 12 was reconciled and the broker reports 86400000 milliseconds. It cannot attribute the change to Alice's request. A nearest-timestamp join is ambiguous because two requests share the same one-second bucket.

The evidence contract joins the API response's resource UID and generation to the controller's observedGeneration, then joins the controller's operation ID to the broker readback. The result is an attributable chain for this change. It is still bounded evidence, not mathematical causality: missing logs, compromised components, clock errors, or an out-of-band broker write can invalidate the story.



## Read the visual

The visual answers which questions each evidence view can support. Audit-only lights identity, intent, and API decision but leaves reconciliation and effect red. Status-only lights reconciliation and broker effect but lacks the actor. The timestamp view appears complete yet displays zero reliable chains because two requests share the window. The stable-key view connects auditID, resource UID plus generation, and operation ID, earning a bounded attributable chain.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this evidence contract for privileged platform changes whose approval and actual effect both matter: retention reductions, access-policy changes, schema enforcement, destructive lifecycle rules, encryption settings, or production feature flags.

**Practical example.** For an EKS-hosted Kafka operator, retain the Kubernetes audit event, resource UID and response generation, controller observedGeneration and operation ID, plus a broker configuration readback. Alert when an accepted generation never reaches observed state or when the data-plane value differs.

**How to decide.** First define the effect that matters and the strongest practical readback. Then name a stable join key at every boundary, set latency and missing-evidence expectations, and test concurrent changes. Use a simpler API audit trail when accepted intent is all the requirement asks for; do not label that as proof of data-plane effect.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
audit={'actor':'alice','intent_ms':86400000,'status':200,'audit_id':'a-91','uid':'topic-17','generation':12}; audit_only={'identity':True,'intent':True,'decision':True,'reconcile':False,'effect':False}
controller={'uid':'topic-17','observed_generation':12,'operation':'op-42'}; broker={'operation':'op-42','retention_ms':86400000}; status_only={'identity':False,'intent':False,'decision':False,'reconcile':True,'effect':True}
requests=[('alice','10:02:11.100'),('automation','10:02:11.500')]; timestamp_candidates=len(requests); time_join='AMBIGUOUS' if timestamp_candidates>1 else 'ATTRIBUTED'
generation_link=(audit['uid'],audit['generation'])==(controller['uid'],controller['observed_generation']); operation_link=controller['operation']==broker['operation']; value_link=audit['intent_ms']==broker['retention_ms']; decision={'generation_link':generation_link,'operation_link':operation_link,'value_link':value_link,'result':'ATTRIBUTABLE' if all([generation_link,operation_link,value_link]) else 'INCOMPLETE'}
```

1. The audit record proves who asked, what value was requested, and that the API accepted it. Effect is still unknown.

   Changed values: `{"audit": {"actor": "alice", "intent_ms": 86400000, "status": 200, "audit_id": "a-91", "uid": "topic-17", "generation": 12}, "audit_only": {"identity": true, "intent": true, "decision": true, "reconcile": false, "effect": false}}`

2. Controller and broker records show reconciled state, but without the API link they do not identify Alice.

   Changed values: `{"controller": {"uid": "topic-17", "observed_generation": 12, "operation": "op-42"}, "broker": {"operation": "op-42", "retention_ms": 86400000}, "status_only": {"identity": false, "intent": false, "decision": false, "reconcile": true, "effect": true}}`

3. Two requests occupy the same one-second search window. Timestamp proximity cannot choose a trustworthy actor.

   Changed values: `{"requests": [["alice", "10:02:11.100"], ["automation", "10:02:11.500"]], "timestamp_candidates": 2, "time_join": "AMBIGUOUS"}`

4. Stable keys and value agreement connect accepted intent to the observed broker state for this bounded example.

   Changed values: `{"generation_link": true, "operation_link": true, "value_link": true, "decision": {"generation_link": true, "operation_link": true, "value_link": true, "result": "ATTRIBUTABLE"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace compares authored dictionaries and deterministic strings. It does not collect, secure, or validate Kubernetes audit events, controller status, broker state, CloudTrail records, or distributed traces.

## Explore (remaining exploration time)

Move through audit-only, status-only, timestamp-joined, and key-joined evidence. Predict which questions each state can answer before revealing the result.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same fixed records as the executed Python replay. It does not run Kubernetes, EKS, a Kafka operator, a broker, CloudTrail, or OpenTelemetry. The custom resource, resource UID, operation ID, actors, and times are synthetic. Kubernetes auditID identifies an API request; Kubernetes does not automatically propagate it through a controller to an external broker. The model assumes the controller emits trustworthy generation and operation fields and that the broker readback is authoritative. Real designs must handle log loss, retries, redaction, admission mutations, multiple reconcilers, compromised components, eventual consistency, retention limits, and out-of-band changes.

## Quiz (4 minutes)

1. The audit event shows Alice's patch and a successful API response. What does it prove?
   - The API accepted an attributable intent; it does not by itself prove the broker changed
   - The broker definitely deleted data immediately
   - Every controller observed generation 12

2. Why join on resource UID plus generation instead of the nearest timestamp?
   - Concurrent requests can be close in time, while UID and generation name the desired-state version the controller observed
   - Timestamps are never present in audit records
   - Generation encrypts the broker configuration

3. Where does the completed toy evidence chain still stop short?
   - It depends on trustworthy, complete instrumentation and cannot rule out log loss, compromised components, or out-of-band writes
   - It cannot identify the API caller
   - It proves all future broker settings will reconcile

4. Choose one privileged data-platform change. Name the identity, intent, decision, reconciliation, and effect records you have today, then mark the missing join key at each boundary.
5. Define the strongest effect observation for that change and one cheaper proxy. Explain when the proxy is sufficient and one failure it could hide.

<details><summary>Answer key — attempt first</summary>

1. The API accepted an attributable intent; it does not by itself prove the broker changed. An API decision is one link. Reconciliation and a data-plane observation require separate evidence.

2. Concurrent requests can be close in time, while UID and generation name the desired-state version the controller observed. Time is useful for search but is a weak identity. The generation link distinguishes adjacent desired states.

3. It depends on trustworthy, complete instrumentation and cannot rule out log loss, compromised components, or out-of-band writes. Attributable evidence is bounded by the integrity and completeness of every component that emits it.

</details>

## Sources

- [Kubernetes documentation: Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) — Current primary documentation checked December 14, 2026. Defines Kubernetes auditing as chronological security-relevant records, the request stages, audit levels, and policy-controlled event contents.; checked 2026-12-14.
- [Kubernetes API reference: kube-apiserver Audit Configuration v1](https://kubernetes.io/docs/reference/config-api/apiserver-audit.v1/) — Current primary API reference checked December 14, 2026. Defines audit event fields including the unique auditID, stage, request URI, verb, user, request object, response object, and response status.; checked 2026-12-14.
- [Kubernetes API reference: Condition](https://kubernetes.io/docs/reference/kubernetes-api/definitions/condition-v1-meta/) — Current primary API reference checked December 14, 2026. Defines observedGeneration as the metadata generation on which a condition was based and explains that an older value means the condition is stale.; checked 2026-12-14.
- [AWS CloudTrail User Guide: record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) — Current AWS primary documentation checked December 14, 2026. Separates userIdentity, eventSource, eventName, requestID, eventID, request parameters, response elements, and other event fields; this supports the lesson's distinction between API-event evidence and downstream effect.; checked 2026-12-14.
- [OpenTelemetry specification: Logs Data Model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) — Current OpenTelemetry primary specification checked December 14, 2026. Defines optional TraceId and SpanId fields for correlating logs that participate in request processing; the lesson uses this as a correlation foundation, not a guarantee of business-effect correctness.; checked 2026-12-14.
