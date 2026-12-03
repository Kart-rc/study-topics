# Synthetic teaching example. No production services are contacted.
change={'symbol':'Client#getLegacyValue(Request)','compatibility':'breaking'}
reach={'enrolled_repositories':80,'manifest_dependents':31}
observed={'indexed_repositories':74,'exact_references':17,'tier1_repositories':4,'fresh_hours':18}
decision={'action':'retain and deprecate','migration_scope':17,'release_gate':'4 tier-1 consumers migrated'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['change', 'reach', 'observed', 'decision']}, indent=2))
