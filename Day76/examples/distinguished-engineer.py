# Synthetic teaching example. No production services are contacted.
replicas=3; gitops_claim={'replicas':3}; hpa_claim={'replicas':5}; timeline=[('gitops',replicas)]
replicas=hpa_claim['replicas']; timeline.append(('hpa',replicas)); replicas=gitops_claim['replicas']; timeline.append(('gitops',replicas)); replicas=hpa_claim['replicas']; timeline.append(('hpa',replicas)); mutations=sum(timeline[i][1]!=timeline[i-1][1] for i in range(1,len(timeline)))
conflict={'manager':'hpa','field':'spec.replicas','owner':'gitops','write':'rejected'}
contract={'gitops_owns':['image','resources','hpa.min','hpa.max'],'hpa_owns':['scale.replicas']}; replicas=min(max(5,3),5); decision={'replicas':replicas,'mutations_after_contract':1,'conflicts':0,'principle':'one authoritative writer per field'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['replicas', 'gitops_claim', 'hpa_claim', 'timeline', 'mutations', 'conflict', 'contract', 'decision']}, indent=2))
