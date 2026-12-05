# Synthetic teaching example. No production services are contacted.
graph={'sandbox':['target','package','internet'],'package':['token'],'token':['ci'],'ci':['restricted'],'target':[],'internet':[],'restricted':[]}; frontier=['sandbox']; reached=set()
while frontier:
 node=frontier.pop(); reached.add(node); frontier += [n for n in graph[node] if n not in reached]
graph['sandbox']=['target','internet']; frontier=['sandbox']; reached_without_package=set()
while frontier:
 node=frontier.pop(); reached_without_package.add(node); frontier += [n for n in graph[node] if n not in reached_without_package]
graph['sandbox']=['target','offline_docs']; graph['offline_docs']=[]; frontier=['sandbox']; allowlisted=set()
while frontier:
 node=frontier.pop(); allowlisted.add(node); frontier += [n for n in graph[node] if n not in allowlisted]
canary={'destination':'restricted','result':'denied','alert_recorded':True}; decision={'known_internal_bridge':'removed','live_egress':'denied','claim':'modeled paths contained under observed policy'}

# Show the final values when run from a terminal.
import json as _json
print(_json.dumps({k: globals()[k] for k in ['graph', 'frontier', 'node', 'canary', 'decision']}, indent=2))
