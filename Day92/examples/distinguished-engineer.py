# Synthetic teaching example. No production services are contacted.
gross = {'North':120, 'South':80, 'West':100}
ledger = {'North':30, 'South':0, 'West':20}
expected = {r: gross[r] - ledger[r] for r in gross}
expected_total = sum(expected.values())
swapped = {'North':20, 'South':0, 'West':30}
candidate = {r: gross[r] - swapped[r] for r in gross}
total_ok = sum(candidate.values()) == expected_total
residual = {r: candidate[r]-expected[r] for r in gross}
region_ok = all(delta == 0 for delta in residual.values())
fixed = {r: gross[r] - ledger[r] for r in gross}
fixed_residual = {r: fixed[r] - expected[r] for r in gross}
fixed_ok = all(delta == 0 for delta in fixed_residual.values())

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['gross', 'ledger', 'expected', 'expected_total', 'swapped', 'candidate', 'total_ok', 'residual', 'region_ok', 'fixed', 'fixed_residual', 'fixed_ok']}, indent=2))
