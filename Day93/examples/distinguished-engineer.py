# Synthetic teaching example. No production services are contacted.
seen = ['Daily controls', 'Generated analyst query']
coverage_known = False
held = not coverage_known or bool(seen)
static = ['Month-end control']
unknown = ['Partner export']
impacted = seen + static
remaining = impacted + unknown
verified_migrations = impacted.copy()
remaining = [p for p in remaining if p not in verified_migrations]
verified_unaffected = ['Partner export']
remaining = [p for p in remaining if p not in verified_unaffected]
coverage_known = True
held = not coverage_known or bool(remaining)

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['seen', 'coverage_known', 'held', 'static', 'unknown', 'impacted', 'remaining', 'verified_migrations', 'verified_unaffected']}, indent=2))
