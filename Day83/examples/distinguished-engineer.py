# Synthetic teaching example. No production services are contacted.
nodes=['serving_row','s3_current','s3_prior','iceberg_snapshot','kafka_key','backup']; dispositions={}; statement={'accounted':0,'unresolved':len(nodes)}
dispositions.update(serving_row='removed',s3_current='delete_marker'); front_door={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions)}
dispositions.update(s3_prior='lifecycle_scheduled',iceberg_snapshot='expiration_scheduled',kafka_key='tombstone_compaction_scheduled'); maintenance={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions),'scheduled':3}
dispositions['backup']='retained_until_2027-01-15'; contract={'accounted':len(dispositions),'unresolved':len(nodes)-len(dispositions),'scheduled_or_retained':4,'claim':'accountable_not_physically_purged'}; decision={'statement':statement,'front_door':front_door,'maintenance':maintenance,'contract':contract,'dispositions':dispositions}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['nodes', 'dispositions', 'statement', 'front_door', 'maintenance', 'contract', 'decision']}, indent=2))
