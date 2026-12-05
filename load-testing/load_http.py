"""Local HTTP benchmark of the actual ChemStoch service; never use on public hosts."""
import argparse, concurrent.futures as cf, json, time, urllib.request, urllib.error, platform, statistics
from datetime import datetime, timezone
from pathlib import Path

def run(base, workers, total, kind):
    url=base+('/health' if kind=='health' else '/api/runs')
    body=None if kind=='health' else json.dumps({'model':'biodiesel','method':'simulate','duration':100,'count':8,'temperature':323}).encode()
    def request(i):
        start=time.perf_counter()
        try:
            req=urllib.request.Request(url,data=body,headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=120) as r:
                d=json.load(r); success=r.status==200 and ('status' in d if kind=='health' else 'metrics' in d)
            err=None if success else 'unexpected response'
        except Exception as e: success=False; err=str(e)
        return {'seconds':time.perf_counter()-start,'success':success,'error':err}
    start=time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=workers) as pool: rows=list(pool.map(request,range(total)))
    elapsed=time.perf_counter()-start
    times=sorted(r['seconds']*1000 for r in rows if r['success']); n=len(times)
    import math
    return {'kind':kind,'max_concurrent_clients':workers,'requests':total,'success':n,'errors':total-n,'elapsed_s':elapsed,'successful_requests_per_s':n/elapsed,'median_ms':statistics.median(times) if n else None,'p95_ms':times[math.ceil(.95*n)-1] if n else None,'error_examples':sorted({r['error'] for r in rows if r['error']})[:5]}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8000); p.add_argument('--output',default='results/load_http.json'); a=p.parse_args(); base=f'http://127.0.0.1:{a.port}'
    with urllib.request.urlopen(base+'/health',timeout=10) as r: health=json.load(r)
    rows=[run(base,w,max(20,w*2),'health') for w in (1,10,50,100)]
    rows += [run(base,w,max(12,w*2),'simulation') for w in (1,5,10,20)]
    rows.append(run(base,100,100,'simulation'))
    report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'client_platform':platform.platform(),'service':health,'protocol':'closed-loop thread pool, local HTTP, 8 scenarios per simulation; no browser rendering; single service configuration','results':rows}
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8'); print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
