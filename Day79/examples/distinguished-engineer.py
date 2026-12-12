# Synthetic teaching example. No production services are contacted.
accepted={'v2':{'PENDING','READY'},'v2.5':{'PENDING','READY','READY_V2'},'v3':{'PENDING','READY','READY_V2'}}; row={'order_id':42,'status':'READY'}; baseline='READS '+row['status'] if row['status'] in accepted['v2'] else 'UNKNOWN_STATUS'
row['status']='READY_V2'; new_reader='READS '+row['status'] if row['status'] in accepted['v3'] else 'UNKNOWN_STATUS'
direct_rollback='READS '+row['status'] if row['status'] in accepted['v2'] else 'UNKNOWN_STATUS'
expanded_rollback='READS AS READY' if row['status'] in accepted['v2.5'] else 'UNKNOWN_STATUS'; decision={'baseline':baseline,'after_v3_write':new_reader,'direct_rollback':direct_rollback,'reader_first_rollback':expanded_rollback,'state_after_rollback':row['status']}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['row', 'baseline', 'new_reader', 'direct_rollback', 'expanded_rollback', 'decision']}, indent=2))
