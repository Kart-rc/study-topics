# Synthetic teaching example. No production services are contacted.
risk={'cross_tenant_auth':5,'duplicate_effect':5,'schema_break':4,'retry_storm':3,'missing_correlation':1}
repeated={'found':['duplicate_effect','schema_break','missing_correlation'],'raw_comments':11,'cost':0.90,'minutes':5}
mixed={'found':['cross_tenant_auth','duplicate_effect','schema_break','retry_storm'],'raw_comments':10,'verified_comments':6,'cost':2.40,'minutes':8}; weighted_coverage=sum(risk[k] for k in mixed['found'])
decision={'routine':'one reviewer plus deterministic tests','high_risk':'mixed reviewers, aggregation, and targeted invariants','residual_risk_owner':'human change owner'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['risk', 'repeated', 'mixed', 'weighted_coverage', 'decision']}, indent=2))
