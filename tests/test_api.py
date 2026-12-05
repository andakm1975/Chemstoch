from fastapi.testclient import TestClient
from app.main import app

def test_api(tmp_path,monkeypatch):
    monkeypatch.setenv('CHEMSTOCH_DB',str(tmp_path/'test.sqlite'))
    c=TestClient(app)
    assert c.get('/').status_code==200
    assert c.get('/health').json()=={'status':'ok','version':'0.2.0'}
    assert c.get('/openapi.json').json()['info']['version']=='0.2.0'
    assert 'v0.2.0' in c.get('/').text
    r=c.post('/api/runs',json={'duration':40,'count':4}); assert r.status_code==200,r.text
    rid=r.json()['id']; assert c.get('/api/runs').json()[0]['id']==rid
    assert c.get(f'/api/runs/{rid}').json()['metrics']==r.json()['metrics']
    assert 'temperature_K' in c.get(f'/api/runs/{rid}/csv').text
    assert c.post('/api/runs',json={'temperature':400}).status_code==422
    assert c.get('/api/runs/999').status_code==404
