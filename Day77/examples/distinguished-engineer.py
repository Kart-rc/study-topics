# Synthetic teaching example. No production services are contacted.
pool={'generation':7,'desired_image':'worker:v1','actual_image':'worker:v1','ready':True,'observed_generation':7}; baseline_gate='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT'
pool['generation']=8; pool['desired_image']='worker:v2'; naive_after_update='GO' if pool['ready'] else 'WAIT'
guarded_before='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT_STALE'; generation_gap=pool['generation']-pool['observed_generation']
pool['actual_image']='worker:v2'; pool['observed_generation']=8; pool['ready']=True; guarded_after='GO' if pool['ready'] and pool['observed_generation']==pool['generation'] else 'WAIT'; decision={'generation':pool['generation'],'observed_generation':pool['observed_generation'],'naive_after_update':naive_after_update,'guarded_before':guarded_before,'guarded_after':guarded_after}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['pool', 'baseline_gate', 'naive_after_update', 'guarded_before', 'generation_gap', 'guarded_after', 'decision']}, indent=2))
