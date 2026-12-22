#!/usr/bin/env python3
"""Author Day89 under the Distinguished-Engineer-only policy."""
from copy import deepcopy
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
DAY = "Day89"
DATE = "2026-12-22"

previous = json.loads((ROOT / "Day88" / "lessons.json").read_text())
lesson = deepcopy(previous[0])
style = lesson["sim"].split("</style>", 1)[0] + "</style>"

requests = [
    {"name": "read catalog metadata", "risk": "low", "healthy": "allow", "degraded": "allow from signed local policy"},
    {"name": "restart failed pipeline", "risk": "medium", "healthy": "allow", "degraded": "allow pre-authorized operation"},
    {"name": "delete production table", "risk": "high", "healthy": "deny", "degraded": "deny; separate break-glass path"},
]

def evaluate(name, policy_online, mode):
    outcomes = []
    for request in requests:
        if policy_online:
            decision = request["healthy"]
        elif mode == "fail open":
            decision = "allow"
        elif mode == "fail closed":
            decision = "deny"
        else:
            decision = "allow" if request["risk"] in ("low", "medium") else "deny"
        outcomes.append({"request": request["name"], "risk": request["risk"], "decision": decision})
    safe_blocked = sum(x["decision"] == "deny" and x["risk"] != "high" for x in outcomes)
    dangerous_allowed = sum(x["decision"] == "allow" and x["risk"] == "high" for x in outcomes)
    return {"name": name, "policy_online": policy_online, "mode": mode, "outcomes": outcomes,
            "safe_blocked": safe_blocked, "dangerous_allowed": dangerous_allowed}

healthy = evaluate("policy service healthy", True, "live decision")
open_outage = evaluate("outage: blanket fail open", False, "fail open")
closed_outage = evaluate("outage: blanket fail closed", False, "fail closed")
bounded = evaluate("outage: bounded degraded mode", False, "risk tiered")
expected_decision = {"healthy": healthy, "open_outage": open_outage, "closed_outage": closed_outage,
                     "bounded": bounded, "rule": "keep dangerous changes denied without blocking pre-authorized safe work"}

lesson.update({
    "title": "A policy-engine outage is an architecture decision—degrade by risk, not convenience",
    "goal": "Treat a central guardrail as part of the availability path, then design explicit degraded behavior for safe, operational, and destructive actions.",
    "tag": "Distinguished Engineer · guardrails · degraded operation",
    "concept": """<p>A building security desk loses its network. Unlock every door and people can keep moving, but so can an intruder. Lock every door and the building is secure, but firefighters and employees cannot do safe work. The useful answer is not a slogan. It is a predesigned rule for each kind of door, plus a separate emergency procedure.</p><p>A central policy engine sits in the execution path whenever an API, deployment, or data-platform action must consult it before proceeding. When that engine times out, <strong>fail open</strong> preserves availability by allowing the request; <strong>fail closed</strong> preserves the guardrail by denying it. Either blanket choice moves risk somewhere else. A Distinguished Engineer should classify actions before the incident: low-risk reads, pre-authorized reversible operations, and high-consequence destructive changes should not inherit one accidental default.</p><p>Design the degraded path as a product. Keep a small, signed, versioned local policy for actions that may continue; put expiries and replay protection around it; deny dangerous changes; provide a separately authenticated, time-bounded, alerted break-glass route; and reconcile every degraded decision when the central service returns. The local classification cannot depend on the service that is unavailable.</p><p><strong>Foundation.</strong> A guardrail that makes synchronous calls joins the availability path. <strong>Current primary guidance.</strong> Kubernetes documents that admission-webhook timeouts are handled by <code>failurePolicy</code>, whose choices are <code>Fail</code> and <code>Ignore</code>; its webhook guidance recommends failing open for mutating webhooks while validating final state, and warns about dependency loops. AWS documents SCPs as permission ceilings rather than grants, recommends staged testing to avoid lockout, and requires controlled, monitored emergency access. <strong>Research status.</strong> This is a synthesis of current operational guidance, not a new research claim or platform breakthrough.</p>""",
    "example": """<p>A synthetic data-platform control plane receives three requests: read catalog metadata, restart a failed pipeline, and delete a production table. With the live policy service healthy, the first two are allowed and the destructive delete is denied.</p><p>During a policy outage, blanket fail-open keeps both safe actions moving but also allows the dangerous delete: <strong>one dangerous action allowed</strong>. Blanket fail-closed blocks the delete but also blocks both safe actions: <strong>two safe actions blocked</strong>. The worked bounded mode uses a signed local rule to allow the catalog read and a pre-authorized restart while continuing to deny the delete, so both toy error counts are zero.</p><p>The bounded result is not free availability. Its local policy can be stale, tampered with, or too broad. The delete can proceed only through a separate break-glass path with strong identity, narrow permission, expiry, alerting, justification, and post-use review. That path is intentionally outside the normal automatic decision shown here.</p>""",
    "use_case": {
        "when": "Use this analysis whenever admission control, authorization, policy-as-code, schema governance, or a platform approval service must answer synchronously before production work can proceed.",
        "example": "For an AWS/Spark/Kafka platform, classify catalog reads, job restarts, schema changes, topic deletion, table deletion, IAM changes, and deployment actions. Keep a small signed allow-list for reversible operations; make destructive actions fail closed; and rehearse an independently authenticated break-glass path.",
        "decision": "Choose behavior per action using consequence, reversibility, compensating detection, maximum degraded duration, and recovery dependency. Prefer an in-process or API-native policy where it removes a network dependency; when a remote engine is necessary, scope calls tightly, set short timeouts, isolate its own recovery path, and measure every bypass or denial."
    },
    "practice": "Switch the same three requests among a healthy policy service, blanket fail-open, blanket fail-closed, and bounded degraded mode. Predict both counters before revealing each view.",
    "boundary": "This is an original local JavaScript teaching world driven by the same three synthetic requests and decision rules as the executed Python replay. It does not execute Kubernetes admission, AWS Organizations, IAM, OPA, Spark, Kafka, or a real policy service. Risk labels are authored inputs, not calculated facts. The bounded mode assumes an authentic, unexpired local rule and pre-authorized operations; it does not model policy distribution, replay, partial failures, concurrency, data loss, identity compromise, or the human break-glass workflow. Real systems need threat modeling, load and failure testing, audit reconciliation, and service-specific controls.",
    "sim": style + """<style>.guard-metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:14px 0}.guard-metric{background:#102d31;border:2px solid #557f7b;border-radius:10px;padding:10px}.guard-metric strong{display:block;color:#d6f4b5;font-size:1.12rem}.guard-viz{background:#edf4ee;border-radius:12px;padding:10px;margin:14px 0}.guard-viz svg{display:block;width:100%;height:auto}.guard-card{padding:13px;background:#24484c;border-left:5px solid #d6f4b5}.guard-note{color:#ffd2aa}@media(max-width:760px){.guard-metrics{grid-template-columns:1fr}}</style><div id=\"world\"><label>policy state <select id=\"guardCase\"><option value=\"healthy\">1 · central policy healthy</option><option value=\"open\">2 · outage: blanket fail open</option><option value=\"closed\">3 · outage: blanket fail closed</option><option value=\"bounded\">4 · outage: bounded degraded mode</option></select></label><div id=\"guardWorld\" class=\"world\"></div></div>""",
    "js": """const guardRequests=[{name:'read catalog metadata',risk:'LOW'},{name:'restart failed pipeline',risk:'MEDIUM'},{name:'delete production table',risk:'HIGH'}];const guardCases={healthy:{decisions:['ALLOW','ALLOW','DENY'],online:true,detail:'The live policy allows the two intended operations and denies the destructive request.'},open:{decisions:['ALLOW','ALLOW','ALLOW'],online:false,detail:'Availability is preserved, but the destructive request crosses the guardrail.'},closed:{decisions:['DENY','DENY','DENY'],online:false,detail:'The destructive request is stopped, but two safe or pre-authorized operations are also blocked.'},bounded:{decisions:['ALLOW','ALLOW','DENY'],online:false,detail:'A signed local rule permits bounded work while the destructive request remains denied.'}};function guardSvg(c){let rows='';guardRequests.forEach((r,i)=>{const y=65+i*88,d=c.decisions[i],good=(d==='ALLOW'&&r.risk!=='HIGH')||(d==='DENY'&&r.risk==='HIGH'),fill=good?'#dff3ce':'#ffe1db',stroke=good?'#277761':'#a43d32';rows+='<rect x=\"25\" y=\"'+y+'\" width=\"235\" height=\"54\" rx=\"9\" fill=\"#fff\" stroke=\"#557f7b\" stroke-width=\"2\"/><text x=\"142\" y=\"'+(y+22)+'\" text-anchor=\"middle\" fill=\"#183a35\" font-size=\"14\">'+r.name+'</text><text x=\"142\" y=\"'+(y+42)+'\" text-anchor=\"middle\" fill=\"#5c6967\" font-size=\"12\">'+r.risk+' RISK</text><path d=\"M270 '+(y+27)+' H392\" stroke=\"#557f7b\" stroke-width=\"3\" marker-end=\"url(#arrow)\"/><rect x=\"407\" y=\"'+y+'\" width=\"160\" height=\"54\" rx=\"9\" fill=\"'+fill+'\" stroke=\"'+stroke+'\" stroke-width=\"3\"/><text x=\"487\" y=\"'+(y+33)+'\" text-anchor=\"middle\" fill=\"#183a35\" font-size=\"15\" font-weight=\"700\">'+d+'</text>'});return '<svg viewBox=\"0 0 600 365\" role=\"img\" aria-label=\"Three requests flowing to allow or deny decisions\"><defs><marker id=\"arrow\" markerWidth=\"8\" markerHeight=\"8\" refX=\"6\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L0,6 L7,3 z\" fill=\"#557f7b\"/></marker></defs><text x=\"142\" y=\"32\" text-anchor=\"middle\" fill=\"#183a35\" font-size=\"17\" font-weight=\"700\">platform request</text><text x=\"487\" y=\"32\" text-anchor=\"middle\" fill=\"#183a35\" font-size=\"17\" font-weight=\"700\">decision</text>'+rows+'<text x=\"300\" y=\"345\" text-anchor=\"middle\" fill=\"#183a35\">Central engine: '+(c.online?'ONLINE':'OFFLINE')+'</text></svg>'}function paintGuard(){const c=guardCases[guardCase.value],safeBlocked=c.decisions.filter((d,i)=>d==='DENY'&&guardRequests[i].risk!=='HIGH').length,dangerousAllowed=c.decisions.filter((d,i)=>d==='ALLOW'&&guardRequests[i].risk==='HIGH').length;guardWorld.innerHTML='<div class=\"guard-metrics\"><div class=\"guard-metric\">central engine<strong>'+(c.online?'online':'offline')+'</strong></div><div class=\"guard-metric\">safe work blocked<strong>'+safeBlocked+'</strong></div><div class=\"guard-metric\">dangerous work allowed<strong>'+dangerousAllowed+'</strong></div></div><div class=\"guard-viz\">'+guardSvg(c)+'</div><p class=\"guard-note\">Prediction check: which error did this fallback choose?</p><p class=\"guard-card\">'+c.detail+'</p>'}guardCase.onchange=paintGuard;paintGuard();""",
    "questions": [
        ["The policy service is offline and every matching action uses fail-open. What happens to the production-table delete in the model?", ["It is allowed, preserving flow but violating the intended destructive-action guardrail", "It is denied because high risk is inferred automatically", "It waits for human approval inside the model"], 0, "Blanket fail-open does not infer risk. The high-consequence request is allowed along with the safe work."],
        ["Why is bounded degraded mode stronger than choosing one global failure policy?", ["It places availability and safety tradeoffs per action, using pre-authored local rules that do not depend on the failed service", "It guarantees the cached policy is current", "It removes the need for emergency access"], 0, "The decision is made before the outage by action class. Authenticity, freshness, and emergency access still need separate controls."],
        ["Where does the bounded design fail even though both toy counters show zero?", ["If the local rule is stale or forged, the risk classification is wrong, or the break-glass path is uncontrolled", "Only if the browser cannot draw the arrows", "It cannot fail because high-risk actions are denied"], 0, "The model assumes the local rule and labels are trustworthy. Real distribution, identity, expiry, bypass, and partial-failure paths can invalidate that assumption."],
    ],
    "walkthrough": {
        "language": "python",
        "steps": [
            {"code": "requests=[{'name':'read catalog metadata','risk':'low','healthy':'allow','degraded':'allow from signed local policy'},{'name':'restart failed pipeline','risk':'medium','healthy':'allow','degraded':'allow pre-authorized operation'},{'name':'delete production table','risk':'high','healthy':'deny','degraded':'deny; separate break-glass path'}]\ndef evaluate(name,online,mode):\n outcomes=[]\n for r in requests:\n  decision=r['healthy'] if online else ('allow' if mode=='fail open' else ('deny' if mode=='fail closed' else ('allow' if r['risk'] in ('low','medium') else 'deny')))\n  outcomes.append({'request':r['name'],'risk':r['risk'],'decision':decision})\n return {'name':name,'policy_online':online,'mode':mode,'outcomes':outcomes}\nhealthy=evaluate('policy service healthy',True,'live decision')", "note": "The healthy engine allows the catalog read and restart, while denying the production-table delete."},
            {"code": "open_outage=evaluate('outage: blanket fail open',False,'fail open'); open_outage['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in open_outage['outcomes']); open_outage['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in open_outage['outcomes'])", "note": "Blanket fail-open preserves both safe actions but also allows one dangerous action."},
            {"code": "closed_outage=evaluate('outage: blanket fail closed',False,'fail closed'); closed_outage['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in closed_outage['outcomes']); closed_outage['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in closed_outage['outcomes'])", "note": "Blanket fail-closed stops the delete but blocks two safe or pre-authorized actions."},
            {"code": "bounded=evaluate('outage: bounded degraded mode',False,'risk tiered'); bounded['safe_blocked']=sum(x['decision']=='deny' and x['risk']!='high' for x in bounded['outcomes']); bounded['dangerous_allowed']=sum(x['decision']=='allow' and x['risk']=='high' for x in bounded['outcomes']); healthy['safe_blocked']=0; healthy['dangerous_allowed']=0; decision={'healthy':healthy,'open_outage':open_outage,'closed_outage':closed_outage,'bounded':bounded,'rule':'keep dangerous changes denied without blocking pre-authorized safe work'}", "note": "The bounded fallback allows the two pre-authored action classes and keeps the destructive action denied."},
        ],
        "expect": {"decision": expected_decision},
        "limit": "This executed Python trace applies authored decisions to three synthetic requests. It proves the displayed branch outcomes and counters, not policy-engine availability, Kubernetes or AWS behavior, security, or fitness for a production control plane.",
    },
    "sources": [
        ["Kubernetes: Dynamic Admission Control", "https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/", "Current Kubernetes primary documentation checked December 22, 2026. It specifies webhook timeouts and that failure handling follows the configured failure policy."],
        ["Kubernetes: Admission Webhook Good Practices", "https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/", "Current Kubernetes primary guidance checked December 22, 2026. It covers dependency loops, high availability, small timeouts, failing open for mutating webhooks, and validating final state."],
        ["AWS Organizations: Service control policies", "https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html", "Current AWS primary documentation checked December 22, 2026. It defines SCPs as permission guardrails rather than grants and recommends staged testing before broad attachment."],
        ["AWS Well-Architected: Employ a centralized identity provider", "https://docs.aws.amazon.com/wellarchitected/latest/framework/fnd02-bp03.html", "Current AWS primary guidance checked December 22, 2026. It describes MFA, restricted access, alerts, post-use review, credential rotation, and justification for break-glass identities."],
    ],
    "visual_explanation": "Each view keeps the same three request rows and changes only the policy-service state and fallback. Green means the decision matches the authored intent; red exposes the chosen error. Blanket fail-open turns the destructive row red, blanket fail-closed turns both safe rows red, and bounded degraded mode restores the intended split without pretending the central engine is online.",
    "written_questions": [
        "Classify five data-platform actions as safe, pre-authorized operational, or destructive. For each, choose outage behavior, maximum degraded duration, evidence, and reconciliation owner.",
        "Design a break-glass path for one destructive production action. Name identity, approval, expiry, permission boundary, alert, evidence, rollback, and post-use review—and one dependency that could make the path unavailable.",
    ],
    "source_checked_on": DATE,
})

for key in ("minutes", "product_sections", "product_comparison", "product_questions", "product_sources", "certification_alignment", "advanced_detail"):
    lesson.pop(key, None)

(ROOT / DAY).mkdir(exist_ok=True)
(ROOT / DAY / "lessons.json").write_text(json.dumps([lesson], indent=2, ensure_ascii=False) + "\n")

state = json.loads((ROOT / "study-state.json").read_text())
state["days"] = [item for item in state["days"] if item.get("generation_key") != DATE and item.get("number") != 89]
state["days"].append({"number": 89, "folder": DAY, "date": DATE, "generation_key": DATE,
                      "status": "generated", "completion": "not_assessed", "review_keys": [],
                      "lesson_slugs": ["distinguished-engineer"],
                      "validation": "Pending local validation; mastery not assessed."})
state["days"].sort(key=lambda item: item["number"])
state["last_generated_day"] = max(item["number"] for item in state["days"])
(ROOT / "study-state.json").write_text(json.dumps(state, indent=2) + "\n")

print("Authored Day89 with one Distinguished Engineer lesson")
