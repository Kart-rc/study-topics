# Synthetic teaching example. No production services are contacted.
baseline={'p99_seconds':0.90}; timeline={'cache_v3_deploy':'10:05','latency_alert':'10:08','p99_seconds':2.40}
exposure={'cache_v3':2.40,'control':0.95}; contributor_likely=exposure['cache_v3'] > 2 * exposure['control']
rollback={'after_cache_rollback':1.55,'residual_above_baseline':round(1.55-baseline['p99_seconds'],2)}
recovery={'after_pool_fix':0.92}; decision={'cache_change':'contributor—rollback','residual':'separate pool investigation','close_when':'p99 returns near 0.90s baseline'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['baseline', 'timeline', 'exposure', 'contributor_likely', 'rollback', 'recovery', 'decision']}, indent=2))
