# Synthetic teaching example. No production services are contacted.
target=3; actual=2; command='ADD_WORKER'; actual+=1; command_ack=False; crash_after_effect=True
if not command_ack: actual+=1
imperative_result={'target':target,'actual':actual,'external_writes':2,'outcome':'overshoot'}
desired=3; actual=2; reported_status=2; actual+=desired-actual; crash_before_status=True; delta_on_retry=desired-actual; actual+=delta_on_retry; reported_status=actual; reconciled={'desired':desired,'actual':actual,'status':reported_status,'retry_external_writes':delta_on_retry}
actual-=1; observed_after_drift=actual; replacement_delta=desired-actual; actual+=replacement_delta; decision={'desired':desired,'observed_after_drift':observed_after_drift,'replacement_delta':replacement_delta,'final_actual':actual,'principle':'recompute from current state'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['target', 'actual', 'command', 'command_ack', 'crash_after_effect', 'imperative_result', 'desired', 'reported_status', 'crash_before_status', 'delta_on_retry', 'reconciled', 'observed_after_drift', 'replacement_delta', 'decision']}, indent=2))
