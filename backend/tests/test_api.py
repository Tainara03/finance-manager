from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Base,engine

def test_crud():
    Base.metadata.create_all(engine)
    c=TestClient(app)
    body=dict(description='Teste',kind='despesa',person='Pessoa',category='Casa',necessity='Essencial',date='2099-01-31',amount=1000,repeat='monthly',count=2)
    r=c.post('/api/transactions',json=body); assert r.status_code==201
    id=r.json()['id']; series=r.json()['series']
    rows=[x for x in c.get('/api/transactions').json() if x['series']==series]
    assert [x['date'] for x in rows]==['2099-01-31','2099-02-28']
    assert c.put(f'/api/transactions/{id}',json={**body,'amount':800}).json()['amount']==800
    assert c.delete(f'/api/transactions/{id}?scope=future').status_code==204
