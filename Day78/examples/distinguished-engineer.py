# Synthetic teaching example. No production services are contacted.
threshold=0.015; min_events=200; canary={'version':'v2','events':20,'errors':0}; observed_rate=canary['errors']/canary['events']; naive='PASS' if observed_rate<=threshold else 'FAIL'
hidden_defect_rate=0.05; zero_error_probability=(1-hidden_defect_rate)**canary['events']; evidence_gate='INCONCLUSIVE' if canary['events']<min_events else naive
canary.update(events=200,errors=10); mature_rate=canary['errors']/canary['events']; mature_bad='PASS' if mature_rate<=threshold else 'FAIL'
fixed={'version':'v2.1','events':200,'errors':2}; fixed_rate=fixed['errors']/fixed['events']; fixed_decision='PASS' if fixed['events']>=min_events and fixed_rate<=threshold else 'FAIL'; decision={'naive_at_20':naive,'evidence_at_20':evidence_gate,'zero_error_probability_pct':round(zero_error_probability*100,2),'v2_at_200':mature_bad,'v2_1_at_200':fixed_decision}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['threshold', 'min_events', 'canary', 'observed_rate', 'naive', 'hidden_defect_rate', 'zero_error_probability', 'evidence_gate', 'mature_rate', 'mature_bad', 'fixed', 'fixed_rate', 'fixed_decision', 'decision']}, indent=2))
