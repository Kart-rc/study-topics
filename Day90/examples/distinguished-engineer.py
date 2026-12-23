# Synthetic teaching example. No production services are contacted.
expected = ("North", "South", "West")
cutoff = 10
visible = {"North": 6, "South": 8, "West": 7}
def on_time(visible):
    return [r for r in expected if r in visible and visible[r] <= cutoff]
ready = on_time(visible)
del visible["West"]
ready = on_time(visible)
visible["West"] = 14
ready = on_time(visible)
visible["West"] = 9
ready = on_time(visible)

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['expected', 'cutoff', 'visible', 'ready']}, indent=2))
