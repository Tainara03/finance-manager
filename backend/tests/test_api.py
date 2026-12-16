from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Base,engine
from app.models.transaction import Transaction

def test_crud():
    Base.metadata.create_all(engine)
    c=TestClient(app)
    body=dict(description='Teste',kind='despesa',person='Pessoa',category='Casa',necessity='Essencial',month='2099-01',planned=1000,actual=900)
    r=c.post('/api/transactions',json=body); assert r.status_code==201
    id=r.json()['id']
    assert any(x['id']==id for x in c.get('/api/transactions?month=2099-01').json())
    assert c.put(f'/api/transactions/{id}',json={**body,'actual':800}).json()['actual']==800
    assert c.delete(f'/api/transactions/{id}').status_code==204
