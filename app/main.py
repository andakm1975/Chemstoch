from pathlib import Path
import sqlite3,json,os,csv,io
from contextlib import closing, contextmanager
from threading import Lock
import logging
from datetime import datetime,timezone
import numpy as np
from fastapi import FastAPI,HTTPException
from fastapi.responses import HTMLResponse,Response
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from .core import scenarios,biodiesel,optimize,oligomer,NAMES,score

app=FastAPI(title='ChemStoch',version='0.2.0')

# SQLite supports a single writer at a time. Keep only short database
# operations under this process-local lock; numerical calculations stay outside it.
_db_lock = Lock()
_initialized_databases = set()
_logger = logging.getLogger(__name__)


@contextmanager
def db():
    path = Path(os.environ.get('CHEMSTOCH_DB', 'data/runs.sqlite')).resolve()
    with _db_lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        needs_init = path not in _initialized_databases or not path.exists()
        if needs_init:
            _initialized_databases.discard(path)
        # timeout is in seconds; SQLite waits for external locks before failing.
        with closing(sqlite3.connect(path, timeout=30.0)) as c:
            if needs_init:
                mode = c.execute('PRAGMA journal_mode=WAL').fetchone()[0]
                if mode.lower() != 'wal':
                    _logger.warning('SQLite WAL unavailable; journal mode: %s', mode)
                with c:
                    c.execute('CREATE TABLE IF NOT EXISTS runs '
                              '(id INTEGER PRIMARY KEY, created TEXT, request TEXT, result TEXT)')
                _initialized_databases.add(path)
            # Commit on success, roll back on error, then close the connection.
            with c:
                yield c

class Request(BaseModel):
    model_config=ConfigDict(allow_inf_nan=False)
    model: Literal['biodiesel','oligomer']='biodiesel'
    method: Literal['simulate','pso','ga','hybrid']='simulate'
    sampler: Literal['mc','lhs','sobol']='lhs'
    duration: float=Field(100,gt=0,le=180)
    temperature: float=Field(323,ge=303.2,le=403.2)
    count: int=Field(8,ge=2,le=32)
    seed: int=Field(42,ge=0,le=2**31-2)
    spread: float=Field(.1,ge=0,le=.2)
    weight: float=Field(.15,ge=0,le=1)
    population: int=Field(10,ge=4,le=24)
    iterations: int=Field(8,ge=1,le=30)

@app.get('/',response_class=HTMLResponse)
def index(): return Path(__file__).with_name('index.html').read_text(encoding='utf-8')

@app.get('/health')
def health(): return {'status':'ok','version':'0.2.0'}

@app.post('/api/runs')
def run(req:Request):
    try:
        if req.model=='oligomer':
            if req.method!='simulate' or req.duration>5: raise ValueError('Черновая модель: только моделирование, длительность до 5 ч.')
            t,y=oligomer(req.temperature,req.duration)
            result={'time':t.tolist(),'series':{name:y[:,i].tolist() for i,name in enumerate(['x1','x2','x3','x4','x5','N'])},'temperature':[req.temperature]*len(t),'metrics':{'Доля x2+x3':float(y[-1,1]+y[-1,2])},'warning':'Предварительная модель; физическая калибровка и валидация не проведены. Время — ч.'}
        else:
            if not 315<=req.temperature<=335: raise ValueError('Для биодизеля температура 315–335 К.')
            if req.duration<10: raise ValueError('Для биодизеля длительность 10–180 мин.')
            if req.sampler=='sobol' and req.count & (req.count-1): raise ValueError('Для Соболя число сценариев должно быть степенью двух.')
            sc=scenarios(req.count,req.seed,req.sampler,req.spread)
            base=np.full(6,req.temperature); hist=[]; neval=0
            if req.method=='simulate': profile=base
            else: profile,hist,neval=optimize(req.method,sc,req.duration,req.weight,req.population,req.iterations,req.seed)
            ev=scenarios(req.count,req.seed+1,req.sampler,req.spread)
            out,t,y,temp=biodiesel(profile,ev,req.duration,history=True)
            baseout=biodiesel(base,ev,req.duration)[0]
            avg=y[:,0].mean(1); keep=np.unique(np.r_[np.arange(0,len(t),max(1,len(t)//100)),len(t)-1])
            result={'time':t[keep].tolist(),'series':{name:avg[keep,i].tolist() for i,name in enumerate(NAMES)},'temperature':temp[0,keep].tolist(),'nodes':profile.tolist(),'history':hist,'evaluations':neval,'metrics':{'Средний выход, %':float(out.mean()*100),'СКО выхода, п.п.':float(out.std()*100),'Базовый выход, %':float(baseout.mean()*100),'Критерий на контрольной выборке':float(score(profile[None,:],ev,req.duration,req.weight)[0])},'warning':'Расчетный пример: независимые равномерные вариации C₀ и множителя скорости, не исходные распределения статьи. Время — мин.'}
        # Serialize the result before acquiring the database lock.
        record = (datetime.now(timezone.utc).isoformat(), req.model_dump_json(),
                  json.dumps(result, ensure_ascii=False, allow_nan=False))
        with db() as c:
            cur = c.execute('INSERT INTO runs(created,request,result) VALUES(?,?,?)', record)
            rid = cur.lastrowid
        return {'id':rid,**result}
    except ValueError as e: raise HTTPException(422,str(e)) from e

@app.get('/api/runs')
def runs():
    with db() as c: rows=c.execute('SELECT id,created,request FROM runs ORDER BY id DESC LIMIT 100').fetchall()
    return [{'id':r[0],'created':r[1],'request':json.loads(r[2])} for r in rows]

@app.get('/api/runs/{rid}')
def get_run(rid:int):
    with db() as c: r=c.execute('SELECT request,result FROM runs WHERE id=?',(rid,)).fetchone()
    if not r: raise HTTPException(404,'Расчет не найден')
    return {'id':rid,'request':json.loads(r[0]),**json.loads(r[1])}

@app.get('/api/runs/{rid}/csv')
def export(rid:int):
    r=get_run(rid); f=io.StringIO(); w=csv.writer(f); names=list(r['series']); w.writerow(['time','temperature_K',*names]); w.writerows(zip(r['time'],r['temperature'],*(r['series'][n] for n in names)))
    return Response(f.getvalue(),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename=run_{rid}.csv'})
