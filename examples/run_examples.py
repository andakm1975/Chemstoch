"""Reproduce example calculations against a running local instance."""
import json, urllib.request
for params in [{'method':m} for m in ('simulate','pso','ga','hybrid')]+[{'model':'oligomer','duration':2.5,'temperature':320}]:
    req=urllib.request.Request('http://127.0.0.1:8000/api/runs', data=json.dumps(params).encode(), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120) as r:
        data=json.load(r)
    print(params,data['metrics'])
