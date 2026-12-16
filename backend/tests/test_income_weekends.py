from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Base, engine


def test_recurring_income_weekends():
    Base.metadata.create_all(engine)
    c = TestClient(app)
    body = dict(description='Salary weekend', kind='receita', person='Person', category='Salário', date='2027-05-01', amount=1000, repeat='monthly', count=4, reference_offset=1)
    response = c.post('/api/transactions', json=body)
    assert response.status_code == 201
    series = response.json()['series']
    rows = [r for r in c.get('/api/transactions').json() if r['series'] == series]
    assert [r['date'] for r in rows] == ['2027-04-30', '2027-06-01', '2027-07-01', '2027-07-30']
    assert [r['reference_month'] for r in rows] == ['2027-06', '2027-07', '2027-08', '2027-09']
    assert c.post('/api/transactions', json={**body, 'repeat':'none'}).json()['date'] == '2027-05-01'
    assert c.post('/api/transactions', json={**body, 'kind':'despesa'}).json()['date'] == '2027-05-01'
    assert c.delete('/api/recurrences/'+series+'?scope=all').status_code == 204
