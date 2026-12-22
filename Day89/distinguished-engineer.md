# A policy-engine outage is an architecture decision—degrade by risk, not convenience

Distinguished Engineer · Day89 · 15 minutes

Treat a central guardrail as part of the availability path, then design explicit degraded behavior for safe, operational, and destructive actions.

## Recall (2 minutes)

<p><a href="../Day50/distinguished-engineer.html">Day50: A pilot that avoids the hard case proves only the easy case</a></p><p>Which pilot is strongest?</p><details><summary>Recall first, then reveal the refresher</summary><p>The reversible shadow workload covering most capabilities. It balances representative evidence with affordable failure.</p></details><p><a href="../Day23/distinguished-engineer.html">Day23: Let the new system observe production before production observes it</a></p><p>Shadow returns $27; legacy returns $25. What sees the customer?</p><details><summary>Recall first, then reveal the refresher</summary><p>$25. The legacy path still owns the response.</p></details>

## Understand (4 minutes)

A building security desk loses its network. Unlock every door and people can keep moving, but so can an intruder. Lock every door and the building is secure, but firefighters and employees cannot do safe work. The useful answer is not a slogan. It is a predesigned rule for each kind of door, plus a separate emergency procedure.

A central policy engine sits in the execution path whenever an API, deployment, or data-platform action must consult it before proceeding. When that engine times out, fail open preserves availability by allowing the request; fail closed preserves the guardrail by denying it. Either blanket choice moves risk somewhere else. A Distinguished Engineer should classify actions before the incident: low-risk reads, pre-authorized reversible operations, and high-consequence destructive changes should not inherit one accidental default.

Design the degraded path as a product. Keep a small, signed, versioned local policy for actions that may continue; put expiries and replay protection around it; deny dangerous changes; provide a separately authenticated, time-bounded, alerted break-glass route; and reconcile every degraded decision when the central service returns. The local classification cannot depend on the service that is unavailable.

Foundation. A guardrail that makes synchronous calls joins the availability path. Current primary guidance. Kubernetes documents that admission-webhook timeouts are handled by failurePolicy, whose choices are Fail and Ignore; its webhook guidance recommends failing open for mutating webhooks while validating final state, and warns about dependency loops. AWS documents SCPs as permission ceilings rather than grants, recommends staged testing to avoid lockout, and requires controlled, monitored emergency access. Research status. This is a synthesis of current operational guidance, not a new research claim or platform breakthrough.



A synthetic data-platform control plane receives three requests: read catalog metadata, restart a failed pipeline, and delete a production table. With the live policy service healthy, the first two are allowed and the destructive delete is denied.

During a policy outage, blanket fail-open keeps both safe actions moving but also allows the dangerous delete: one dangerous action allowed. Blanket fail-closed blocks the delete but also blocks both safe actions: two safe actions blocked. The worked bounded mode uses a signed local rule to allow the catalog read and a pre-authorized restart while continuing to deny the delete, so both toy error counts are zero.

The bounded result is not free availability. Its local policy can be stale, tampered with, or too broad. The delete can proceed only through a separate break-glass path with strong identity, narrow permission, expiry, alerting, justification, and post-use review. That path is intentionally outside the normal automatic decision shown here.



## Read the visual

Each view keeps the same three request rows and changes only the policy-service state and fallback. Green means the decision matches the authored intent; red exposes the chosen error. Blanket fail-open turns the destructive row red, blanket fail-closed turns both safe rows red, and bounded degraded mode restores the intended split without pretending the central engine is online.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this analysis whenever admission control, authorization, policy-as-code, schema governance, or a platform approval service must answer synchronously before production work can proceed.

**Practical example.** For an AWS/Spark/Kafka platform, classify catalog reads, job restarts, schema changes, topic deletion, table deletion, IAM changes, and deployment actions. Keep a small signed allow-list for reversible operations; make destructive actions fail closed; and rehearse an independently authenticated break-glass path.

**How to decide.** Choose behavior per action using consequence, reversibility, compensating detection, maximum degraded duration, and recovery dependency. Prefer an in-process or API-native policy where it removes a network dependency; when a remote engine is necessary, scope calls tightly, set short timeouts, isolate its own recovery path, and measure every bypass or denial.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
requests=[{'name':'read catalog metadata','risk':'low','healthy':'allow','degraded':'allow from signed local policy'},{'name':'restart failed pipeline','risk':'medium','healthy':'allow','degraded':'allow pre-authorized operation'},{'name':'delete production table','risk':'high','healthy':'deny','degraded':'deny; separate break-glass path'}]
def evaluate(name,online,mode):
 outcomes=[]
 for r in requests:
  decision=r['healthy'] if online else ('allow' if mode=='fail open' else ('deny' if mode=='fail closed' else ('allow' if r['risk'] in ('low','medium') else 'deny')))
  outcomes.append({'request':r['name'],'risk':r['risk'],'decision':decision})
 return {'name':name,'policy_online':online,'mode':mode,'outcomes':outcomes}
healthy=evaluate('policy service healthy',True,'live decision')
open_outage=evaluate('outage: blanket fail open',False,'fail open'); open_outage['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in open_outage['outcomes']); open_outage['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in open_outage['outcomes'])
closed_outage=evaluate('outage: blanket fail closed',False,'fail closed'); closed_outage['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in closed_outage['outcomes']); closed_outage['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in closed_outage['outcomes'])
bounded=evaluate('outage: bounded degraded mode',False,'risk tiered'); bounded['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in bounded['outcomes']); bounded['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in bounded['outcomes']); healthy['safe_blocked']=0; healthy['dangerous_allowed']=0; decision={'healthy':healthy,'open_outage':open_outage,'closed_outage':closed_outage,'bounded':bounded,'rule':'keep dangerous changes denied without blocking pre-authorized safe work'}
```

1. The healthy engine allows the catalog read and restart, while denying the production-table delete.

   Changed values: `{"requests": [{"name": "read catalog metadata", "risk": "low", "healthy": "allow", "degraded": "allow from signed local policy"}, {"name": "restart failed pipeline", "risk": "medium", "healthy": "allow", "degraded": "allow pre-authorized operation"}, {"name": "delete production table", "risk": "high", "healthy": "deny", "degraded": "deny; separate break-glass path"}], "healthy": {"name": "policy service healthy", "policy_online": true, "mode": "live decision", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "deny"}]}}`

2. Blanket fail-open preserves both safe actions but also allows one dangerous action.

   Changed values: `{"open_outage": {"name": "outage: blanket fail open", "policy_online": false, "mode": "fail open", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "allow"}], "safe_blocked": 0, "dangerous_allowed": 1}}`

3. Blanket fail-closed stops the delete but blocks two safe or pre-authorized actions.

   Changed values: `{"closed_outage": {"name": "outage: blanket fail closed", "policy_online": false, "mode": "fail closed", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "deny"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "deny"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 2, "dangerous_allowed": 0}}`

4. The bounded fallback allows the two pre-authored action classes and keeps the destructive action denied.

   Changed values: `{"healthy": {"name": "policy service healthy", "policy_online": true, "mode": "live decision", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 0, "dangerous_allowed": 0}, "bounded": {"name": "outage: bounded degraded mode", "policy_online": false, "mode": "risk tiered", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 0, "dangerous_allowed": 0}, "decision": {"healthy": {"name": "policy service healthy", "policy_online": true, "mode": "live decision", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 0, "dangerous_allowed": 0}, "open_outage": {"name": "outage: blanket fail open", "policy_online": false, "mode": "fail open", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "allow"}], "safe_blocked": 0, "dangerous_allowed": 1}, "closed_outage": {"name": "outage: blanket fail closed", "policy_online": false, "mode": "fail closed", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "deny"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "deny"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 2, "dangerous_allowed": 0}, "bounded": {"name": "outage: bounded degraded mode", "policy_online": false, "mode": "risk tiered", "outcomes": [{"request": "read catalog metadata", "risk": "low", "decision": "allow"}, {"request": "restart failed pipeline", "risk": "medium", "decision": "allow"}, {"request": "delete production table", "risk": "high", "decision": "deny"}], "safe_blocked": 0, "dangerous_allowed": 0}, "rule": "keep dangerous changes denied without blocking pre-authorized safe work"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace applies authored decisions to three synthetic requests. It proves the displayed branch outcomes and counters, not policy-engine availability, Kubernetes or AWS behavior, security, or fitness for a production control plane.

## Explore (remaining exploration time)

Switch the same three requests among a healthy policy service, blanket fail-open, blanket fail-closed, and bounded degraded mode. Predict both counters before revealing each view.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same three synthetic requests and decision rules as the executed Python replay. It does not execute Kubernetes admission, AWS Organizations, IAM, OPA, Spark, Kafka, or a real policy service. Risk labels are authored inputs, not calculated facts. The bounded mode assumes an authentic, unexpired local rule and pre-authorized operations; it does not model policy distribution, replay, partial failures, concurrency, data loss, identity compromise, or the human break-glass workflow. Real systems need threat modeling, load and failure testing, audit reconciliation, and service-specific controls.

## Quiz (4 minutes)

1. The policy service is offline and every matching action uses fail-open. What happens to the production-table delete in the model?
   - It is allowed, preserving flow but violating the intended destructive-action guardrail
   - It is denied because high risk is inferred automatically
   - It waits for human approval inside the model

2. Why is bounded degraded mode stronger than choosing one global failure policy?
   - It places availability and safety tradeoffs per action, using pre-authored local rules that do not depend on the failed service
   - It guarantees the cached policy is current
   - It removes the need for emergency access

3. Where does the bounded design fail even though both toy counters show zero?
   - If the local rule is stale or forged, the risk classification is wrong, or the break-glass path is uncontrolled
   - Only if the browser cannot draw the arrows
   - It cannot fail because high-risk actions are denied

4. Classify five data-platform actions as safe, pre-authorized operational, or destructive. For each, choose outage behavior, maximum degraded duration, evidence, and reconciliation owner.
5. Design a break-glass path for one destructive production action. Name identity, approval, expiry, permission boundary, alert, evidence, rollback, and post-use review—and one dependency that could make the path unavailable.

<details><summary>Answer key — attempt first</summary>

1. It is allowed, preserving flow but violating the intended destructive-action guardrail. Blanket fail-open does not infer risk. The high-consequence request is allowed along with the safe work.

2. It places availability and safety tradeoffs per action, using pre-authored local rules that do not depend on the failed service. The decision is made before the outage by action class. Authenticity, freshness, and emergency access still need separate controls.

3. If the local rule is stale or forged, the risk classification is wrong, or the break-glass path is uncontrolled. The model assumes the local rule and labels are trustworthy. Real distribution, identity, expiry, bypass, and partial-failure paths can invalidate that assumption.

</details>

## Sources

- [Kubernetes: Dynamic Admission Control](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/) — Current Kubernetes primary documentation checked December 22, 2026. It specifies webhook timeouts and that failure handling follows the configured failure policy.; checked 2026-12-22.
- [Kubernetes: Admission Webhook Good Practices](https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/) — Current Kubernetes primary guidance checked December 22, 2026. It covers dependency loops, high availability, small timeouts, failing open for mutating webhooks, and validating final state.; checked 2026-12-22.
- [AWS Organizations: Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) — Current AWS primary documentation checked December 22, 2026. It defines SCPs as permission guardrails rather than grants and recommends staged testing before broad attachment.; checked 2026-12-22.
- [AWS Well-Architected: Employ a centralized identity provider](https://docs.aws.amazon.com/wellarchitected/latest/framework/fnd02-bp03.html) — Current AWS primary guidance checked December 22, 2026. It describes MFA, restricted access, alerts, post-use review, credential rotation, and justification for break-glass identities.; checked 2026-12-22.
