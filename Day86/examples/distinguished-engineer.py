# Synthetic teaching example. No production services are contacted.
demand=80; dynamic={'A':40,'B':20,'C':20}; normal={'existing_capacity':sum(dynamic.values()),'served':min(demand,sum(dynamic.values())),'shortfall':max(0,demand-sum(dynamic.values())),'control_plane_actions':0}
dynamic_after_failure={'A':0,'B':20,'C':20}; control_plane='unavailable'; coupled={'existing_capacity':sum(dynamic_after_failure.values()),'needed_launch':40,'served':sum(dynamic_after_failure.values()),'shortfall':demand-sum(dynamic_after_failure.values()),'control_plane_actions_blocked':1}
preprovisioned={'A':40,'B':40,'C':40}; static_after_failure={'A':0,'B':40,'C':40}; static_recovery={'standing_capacity':sum(preprovisioned.values()),'remaining_capacity':sum(static_after_failure.values()),'served':min(demand,sum(static_after_failure.values())),'shortfall':max(0,demand-sum(static_after_failure.values())),'control_plane_actions':0,'standing_overhead_pct':50}
surge_demand=105; bounded={'served':min(surge_demand,static_recovery['remaining_capacity']),'shortfall':max(0,surge_demand-static_recovery['remaining_capacity']),'action':'shed_or_delay_tier_2'}; decision={'normal':normal,'coupled':coupled,'static_recovery':static_recovery,'surge_boundary':bounded,'rule':'prepare the failure state before failure'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['demand', 'dynamic', 'normal', 'dynamic_after_failure', 'control_plane', 'coupled', 'preprovisioned', 'static_after_failure', 'static_recovery', 'surge_demand', 'bounded', 'decision']}, indent=2))
