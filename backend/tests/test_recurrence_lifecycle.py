from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Session
from app.models.transaction import Recurrence, Transaction
from sqlalchemy import select


def test_orphan_and_series_deletion():
    c = TestClient(app)
    body = dict(description='Lifecycle',kind='despesa',person='Lifecycle person',category='Outros',date='2099-01-01',amount=1000,repeat='monthly',count=2)
    r = c.post('/api/transactions',json=body).json()
    series = r['series']
    assert c.delete('/api/transactions/'+str(r['id'])+'?scope=all').status_code == 204
    with Session() as s:
        assert s.get(Recurrence,series) is None
        s.add(Recurrence(id='orphan-test',config=body,generated=2,active=True)); s.commit()
    assert not any(x['rule_id']=='orphan-test' for x in c.get('/api/recurrences').json())
    with Session() as s: assert s.get(Recurrence,'orphan-test') is None


def test_end_preserves_history():
    c = TestClient(app)
    body = dict(description='End test',kind='despesa',person='Lifecycle person',category='Outros',date='2020-01-01',amount=1000,repeat='monthly',count=2)
    r = c.post('/api/transactions',json=body).json()
    series = r['series']
    assert c.delete('/api/recurrences/'+series+'?scope=end').status_code == 204
    assert next(x for x in c.get('/api/recurrences').json() if x['rule_id']==series)['status']=='encerrada'
    with Session() as s: assert len(list(s.scalars(select(Transaction).where(Transaction.series==series))))==2


def test_completion_requires_scheduled_end():
    from datetime import date
    from app.api.transactions import recurrence_status
    rule = Recurrence(id='status-test', config=dict(description='Test',kind='despesa',person='Person',category='Outros',date='2099-01-01',amount=1000,repeat='monthly',count=2),generated=2,active=True)
    assert recurrence_status(rule, [], date(2099,1,15)) == 'ativa'
    assert recurrence_status(rule, [], date(2099,2,2)) == 'concluida'


def test_only_two_management_actions():
    c = TestClient(app)
    body = dict(description='Management',kind='despesa',person='Person',category='Outros',date='2099-01-01',amount=1000,repeat='monthly',count=2)
    series = c.post('/api/transactions',json=body).json()['series']
    assert c.delete('/api/recurrences/'+series+'?scope=rule').status_code == 422
    assert c.delete('/api/recurrences/'+series+'?scope=end').status_code == 204
    with Session() as s:
        assert s.get(Recurrence,series).ended_on is not None
        assert not list(s.scalars(select(Transaction).where(Transaction.series==series)))
    assert c.delete('/api/recurrences/'+series+'?scope=all').status_code == 204
    with Session() as s: assert s.get(Recurrence,series) is None


def test_indefinite_recurrence_remains_active():
    from datetime import date
    from app.api.transactions import recurrence_status
    rule = Recurrence(id='indefinite-test', config=dict(description='Subscription',kind='despesa',person='Person',category='Outros',date='2020-01-01',amount=1000,repeat='monthly',end_mode='never'),generated=120,active=True)
    assert recurrence_status(rule, [], date(2035,1,1)) == 'ativa'
    rule.active = False
    assert recurrence_status(rule, [], date(2035,1,1)) == 'encerrada'
