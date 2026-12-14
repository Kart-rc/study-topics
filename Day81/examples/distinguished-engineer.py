# Synthetic teaching example. No production services are contacted.
audit={'actor':'alice','intent_ms':86400000,'status':200,'audit_id':'a-91','uid':'topic-17','generation':12}; audit_only={'identity':True,'intent':True,'decision':True,'reconcile':False,'effect':False}
controller={'uid':'topic-17','observed_generation':12,'operation':'op-42'}; broker={'operation':'op-42','retention_ms':86400000}; status_only={'identity':False,'intent':False,'decision':False,'reconcile':True,'effect':True}
requests=[('alice','10:02:11.100'),('automation','10:02:11.500')]; timestamp_candidates=len(requests); time_join='AMBIGUOUS' if timestamp_candidates>1 else 'ATTRIBUTED'
generation_link=(audit['uid'],audit['generation'])==(controller['uid'],controller['observed_generation']); operation_link=controller['operation']==broker['operation']; value_link=audit['intent_ms']==broker['retention_ms']; decision={'generation_link':generation_link,'operation_link':operation_link,'value_link':value_link,'result':'ATTRIBUTABLE' if all([generation_link,operation_link,value_link]) else 'INCOMPLETE'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['audit', 'audit_only', 'controller', 'broker', 'status_only', 'requests', 'timestamp_candidates', 'time_join', 'generation_link', 'operation_link', 'value_link', 'decision']}, indent=2))
