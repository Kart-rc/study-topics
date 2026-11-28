# Synthetic teaching example. No production services are contacted.
baseline={'kind':'Deployment','hpa_target':12,'gitops_action':'preserve','replicas':12}
isolated={'change_a':{'kind':'Rollout','replicas':12},'change_b':{'diff_rule':'new exclusions','replicas':12}}
combined={'kind':'Rollout','diff_rule':'new exclusions','after_hpa':12,'after_gitops_sync':2,'invariant_holds':False}
decision={'action':'block combined rollout','test':'compose changes at shared controller','invariant':'GitOps must not write HPA-owned replicas'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['baseline', 'isolated', 'combined', 'decision']}, indent=2))
