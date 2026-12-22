# Synthetic teaching example. No production services are contacted.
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

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['requests', 'healthy', 'open_outage', 'closed_outage', 'bounded', 'decision']}, indent=2))
