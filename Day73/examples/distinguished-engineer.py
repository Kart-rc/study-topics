# Synthetic teaching example. No production services are contacted.
writes=['orders','customers','fraud','orders','pricing','customers','orders','fraud']; rtt_ms=25; global_finish_ms=len(writes)*rtt_ms; global_blocked=len(writes)-1
segments={'A':['orders','fraud'],'B':['customers','pricing']}; segment_counts={s:sum(w in keys for w in writes) for s,keys in segments.items()}; segment_finish_ms=max(segment_counts.values())*rtt_ms
from collections import Counter
per_key=Counter(writes); per_key_finish_ms=max(per_key.values())*rtt_ms; cross_key_safe=False
joint_fence={'keys':['customers','fraud'],'operation':'delete-retention-policy','atomic':True}; decision={'default':'per-product CAS','exception':'explicit joint fence','makespan_ms':75,'cross_key_safe':True}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['writes', 'rtt_ms', 'global_finish_ms', 'global_blocked', 'segments', 'segment_counts', 'segment_finish_ms', 'per_key', 'per_key_finish_ms', 'cross_key_safe', 'joint_fence', 'decision']}, indent=2))
