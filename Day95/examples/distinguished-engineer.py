# Synthetic teaching example. No production services are contacted.
expected = [('payments.amount_cents','net.amount_cents','DIRECT'),
            ('payments.status','net','INDIRECT/FILTER')]
def extract(mode):
    value = ('payments.fee_cents' if mode == 'wrong_source'
             else 'payments.amount_cents', 'net.amount_cents', 'DIRECT')
    if mode == 'drop_filter':
        return [value]
    kind = 'DIRECT' if mode == 'wrong_kind' else 'INDIRECT/FILTER'
    return [value, ('payments.status', 'net', kind)]
baseline = extract('normal')
modes = ['wrong_source','drop_filter','wrong_kind']
variants = {mode:extract(mode) for mode in modes}
count_caught = [mode for mode,edges in variants.items() if len(edges) != len(expected)]
exact_caught = [mode for mode,edges in variants.items() if sorted(edges) != sorted(expected)]
baseline_ok = sorted(baseline) == sorted(expected)

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['expected', 'baseline', 'modes', 'variants', 'count_caught', 'exact_caught', 'baseline_ok']}, indent=2))
