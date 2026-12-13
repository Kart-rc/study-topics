# Synthetic teaching example. No production services are contacted.
required=['files','discover','conflict','access','policy']; evidence=['files']; format_only=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.extend(['discover','conflict']); rest_core=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.append('access'); access_ready=f"BLOCKED {len(evidence)}/{len(required)}"
evidence.append('policy'); full_contract=f"READY {len(evidence)}/{len(required)}"; decision={'format_only':format_only,'rest_core':rest_core,'access_ready':access_ready,'full_contract':full_contract,'evidence':evidence.copy()}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['required', 'evidence', 'format_only', 'rest_core', 'access_ready', 'full_contract', 'decision']}, indent=2))
