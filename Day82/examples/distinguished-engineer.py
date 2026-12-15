# Synthetic teaching example. No production services are contacted.
teams={'emr':{'identity','ci','observability'},'eks':{'identity','ci','container','observability'},'lambda':{'identity','ci','serverless','observability'}}; total_needs=sum(map(len,teams.values())); portal={'teams':0,'needs':0}
eks_bundle={'identity','ci','container','observability'}; bundle_adopters=['eks']; forced={'teams':len(bundle_adopters),'needs':len(teams['eks'])}
available=set().union(*teams.values()); loose={'teams':sum(needs<=available for needs in teams.values()),'needs':sum(len(needs & available) for needs in teams.values()),'bespoke_bridges':len(teams)}
shared_contract={'resource_id','owner_lifecycle','change_audit'}; graph={'teams':loose['teams'],'needs':loose['needs'],'bespoke_bridges':0,'shared_contracts':len(shared_contract)}; decision={'portal':portal,'forced':forced,'loose':loose,'graph':graph}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['total_needs', 'portal', 'bundle_adopters', 'forced', 'loose', 'graph', 'decision']}, indent=2))
