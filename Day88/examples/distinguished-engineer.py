# Synthetic teaching example. No production services are contacted.
controls=['customer data','metadata/config','identity/control plane','key custody','operations/support','disconnected continuity']; evaluate=lambda name,inside:{'name':name,'inside':inside,'outside':[c for c in controls if c not in inside],'inside_count':len(inside),'outside_count':len(controls)-len(inside),'control_coverage_pct':round(len(inside)/len(controls)*100)}; region_only=evaluate('region only',['customer data'])
key_custody=evaluate('region plus external keys',['customer data','key custody'])
bounded_ops=evaluate('bounded data and operations',['customer data','metadata/config','key custody','operations/support'])
independent=evaluate('independent operating boundary',controls); decision={'region_only':region_only,'key_custody':key_custody,'bounded_ops':bounded_ops,'independent':independent,'rule':'map control dependencies to the stated sovereignty requirement'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['controls', 'region_only', 'key_custody', 'bounded_ops', 'independent', 'decision']}, indent=2))
