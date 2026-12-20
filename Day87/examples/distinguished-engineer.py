# Synthetic teaching example. No production services are contacted.
legacy_fixed_k=60; legacy_per_workflow_k=0.4; new_fixed_k=25; new_per_workflow_k=0.25; baseline={'migrated':0,'remaining':100,'legacy_cost_k':100.0,'new_cost_k':0,'total_cost_k':100.0,'operating_paths':1}
migrated=80; remaining=20; wave={'migrated':migrated,'remaining':remaining,'legacy_cost_k':round(legacy_fixed_k+legacy_per_workflow_k*remaining,2),'new_cost_k':round(new_fixed_k+new_per_workflow_k*migrated,2)}; wave['total_cost_k']=round(wave['legacy_cost_k']+wave['new_cost_k'],2); wave['operating_paths']=2
migrated=99; remaining=1; straggler={'migrated':migrated,'remaining':remaining,'legacy_cost_k':round(legacy_fixed_k+legacy_per_workflow_k*remaining,2),'new_cost_k':round(new_fixed_k+new_per_workflow_k*migrated,2),'blocker':'one active dependency'}; straggler['total_cost_k']=round(straggler['legacy_cost_k']+straggler['new_cost_k'],2); straggler['operating_paths']=2
closure={'acceptance_passed':True,'fallback_expired':True,'active_dependencies':0,'required_history_archived':True,'owner_approved':True}; closed={'migrated':100,'remaining':0,'legacy_cost_k':0,'new_cost_k':round(new_fixed_k+new_per_workflow_k*100,2),'total_cost_k':50.0,'operating_paths':1}; decision={'baseline':baseline,'wave':wave,'straggler':straggler,'closure_evidence':closure,'closed':closed,'rule':'migration value requires safe source retirement'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['legacy_fixed_k', 'legacy_per_workflow_k', 'new_fixed_k', 'new_per_workflow_k', 'baseline', 'migrated', 'remaining', 'wave', 'straggler', 'closure', 'closed', 'decision']}, indent=2))
