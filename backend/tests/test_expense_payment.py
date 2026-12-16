from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Session
from app.models.transaction import BudgetPlan


def test_payment_only_for_expenses():
    c = TestClient(app)
    body = dict(description='Teste pagamento', person='Pessoa', category='Outros', date='2026-01-01', amount=1000, payment='Pix')
    for kind in ('receita', 'cofrinho', 'investimento', 'despesa'):
        r = c.post('/api/transactions', json={**body, 'kind':kind})
        assert r.status_code == 201, r.text
        assert r.json()['payment'] == ('Pix' if kind == 'despesa' else None)
        assert c.delete('/api/transactions/'+str(r.json()['id'])).status_code == 204


def test_empty_person_plan_does_not_block_delete():
    c = TestClient(app)
    c.get('/api/parameters')
    name = 'Pessoa plano vazio'
    assert c.post('/api/parameters', json=dict(group='person', name=name)).status_code == 200
    p = next(p for p in c.get('/api/parameters').json() if p['group']=='person' and p['name']==name)
    with Session() as s:
        s.add(BudgetPlan(month='2098-01', ongoing=False, config={'plans':{'person:'+name:[{'minimum':0,'savings':0,'investments':0}]},'destinations':{}})); s.commit()
    assert c.delete('/api/parameters/'+str(p['id'])).status_code == 204
    with Session() as s:
        assert 'person:'+name not in s.get(BudgetPlan,'2098-01').config['plans']
