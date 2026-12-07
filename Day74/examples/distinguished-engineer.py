# Synthetic teaching example. No production services are contacted.
arrivals={'critical':30,'standard':40,'batch':50}; capacity=80; offered=sum(arrivals.values()); queue_after_10s=max(0,offered-capacity)*10; drain_delay_s=queue_after_10s/capacity
flat_admitted={'critical':20,'standard':27,'batch':33}; flat_rejected={k:arrivals[k]-flat_admitted[k] for k in arrivals}; flat_total=sum(flat_admitted.values())
priority_admitted={'critical':30,'standard':40,'batch':10}; priority_deferred={k:arrivals[k]-priority_admitted[k] for k in arrivals}; priority_headroom=capacity-sum(priority_admitted.values())
target=70; guarded_admitted={'critical':30,'standard':35,'batch':5}; guarded_deferred={k:arrivals[k]-guarded_admitted[k] for k in arrivals}; retry_budget_per_s=2; decision={'target_rps':target,'admitted':guarded_admitted,'deferred_per_s':sum(guarded_deferred.values()),'headroom_rps':capacity-target,'retry_budget_per_s':retry_budget_per_s}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['arrivals', 'capacity', 'offered', 'queue_after_10s', 'drain_delay_s', 'flat_admitted', 'flat_rejected', 'flat_total', 'priority_admitted', 'priority_deferred', 'priority_headroom', 'target', 'guarded_admitted', 'guarded_deferred', 'retry_budget_per_s', 'decision']}, indent=2))
