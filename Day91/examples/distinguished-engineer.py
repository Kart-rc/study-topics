# Synthetic teaching example. No production services are contacted.
ingress = 600
outage_minutes = 30
backlog = ingress * outage_minutes
target = 60
def remaining(transform, sink, minute):
    net = min(transform, sink) - ingress
    return max(0, backlog - net * minute)
restart_left = remaining(600, 750, target)
spark_only_left = remaining(1200, 750, target)
required_output = ingress + backlog / target
joint_left = remaining(1200, 900, target)

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['ingress', 'outage_minutes', 'backlog', 'target', 'restart_left', 'spark_only_left', 'required_output', 'joint_left']}, indent=2))
