# Synthetic teaching example. No production services are contacted.
baseline={'cost_k':120,'input_k_tb':12,'successful_k_tb':10.8}; baseline['per_input']=round(baseline['cost_k']/baseline['input_k_tb'],2); baseline['per_success']=round(baseline['cost_k']/baseline['successful_k_tb'],2)
current={'cost_k':105,'input_k_tb':12,'successful_k_tb':8}; current['bill_change_pct']=round((current['cost_k']/baseline['cost_k']-1)*100,1); current['per_input']=round(current['cost_k']/current['input_k_tb'],2)
current['per_success']=int((current['cost_k']/current['successful_k_tb'])*100+0.5)/100; current['success_unit_change_pct']=round(((current['cost_k']/current['successful_k_tb'])/(baseline['cost_k']/baseline['successful_k_tb'])-1)*100,1)
allocation={'productive_k':72,'failed_retry_k':18,'shared_idle_k':15}; modeled={'cost_k':72+4+15,'successful_k_tb':10}; modeled['per_success']=round(modeled['cost_k']/modeled['successful_k_tb'],2); decision={'baseline':baseline,'current':current,'allocation':allocation,'modeled_fix':modeled,'claim':'test_retry_waste_hypothesis'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['baseline', 'current', 'allocation', 'modeled', 'decision']}, indent=2))
