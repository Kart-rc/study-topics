# Synthetic teaching example. No production services are contacted.
expected = ('run-42', 'payments.amount_cents → settlements.net_cents')
deadline = 5
def gate(received, run, edge, minute):
    if not received: return 'Receipt missing'
    if run != expected[0]: return 'Wrong run'
    if edge != expected[1]: return 'Wrong edge'
    return 'Late readback' if minute > deadline else 'Ready for operator'
stale = gate(True, 'run-41', expected[1], 2)
lost = gate(False, None, None, None)
wrong = gate(True, 'run-42', 'payments.fee_cents → settlements.net_cents', 3)
late = gate(True, *expected, 7)
fixed = gate(True, *expected, 3)

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['expected', 'deadline', 'stale', 'lost', 'wrong', 'late', 'fixed']}, indent=2))
