# Synthetic teaching example. No production services are contacted.
shared_limit=100; demand={'A':85,'B':20}; shared={'A':min(demand['A'],shared_limit),'B':min(demand['B'],max(0,shared_limit-demand['A']))}; shared['B_shortfall']=demand['B']-shared['B']; shared['failure_domain_tenants']=2
raised_limit=140; surge={'A':125,'B':20}; raised={'A':min(surge['A'],raised_limit),'B':min(surge['B'],max(0,raised_limit-surge['A']))}; raised['B_shortfall']=surge['B']-raised['B']; raised['failure_domain_tenants']=2
caps={'A':70,'B':30}; budgeted={name:min(surge[name],caps[name]) for name in ('A','B')}; budgeted['A_shortfall']=surge['A']-budgeted['A']; budgeted['B_shortfall']=surge['B']-budgeted['B']; budgeted['failure_domain_tenants']=2
cell_state={'A':'impaired','B':'healthy'}; cells={'A_served':0,'B_served':min(surge['B'],caps['B']),'impacted_tenants':1,'shared_router':'still_shared'}; decision={'shared':shared,'raised':raised,'budgeted':budgeted,'cells':cells,'rule':'headroom != fairness != isolation'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['shared_limit', 'demand', 'shared', 'raised_limit', 'surge', 'raised', 'caps', 'budgeted', 'cell_state', 'cells', 'decision']}, indent=2))
