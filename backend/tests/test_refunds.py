from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Base, engine


def test_refund_and_initial_installment():
    Base.metadata.create_all(engine)
    c = TestClient(app)
    card = c.post('/api/cards', json=dict(name='Refund test', owner='Person', closing_day=25, due_day=5)).json()['id']
    body = dict(description='Refund test', kind='despesa', person='Person', category='Outros', payment='Crédito', card_id=card, date='2026-11-10', amount=10000, installments=10, first_installment=5)
    result = c.post('/api/transactions', json=body)
    assert result.status_code == 201, result.text
    row = result.json()
    assert row['date'] == '2027-04-05' and row['installment_number'] == 5
    assert row['amount'] == 1000
    refund = c.post('/api/transactions', json={**body, 'kind':'estorno', 'amount':500, 'first_invoice':'2027-04'})
    assert refund.status_code == 201, refund.text
    r = refund.json()
    assert r['kind'] == 'estorno' and r['card_id'] == card and r['reference_month'] == '2027-04'
    assert r['amount'] == 500 and r['installment_group'] is None
    assert c.delete('/api/transactions/'+str(row['id'])+'?scope=all').status_code == 204
    assert c.delete('/api/transactions/'+str(r['id'])).status_code == 204
    assert c.delete('/api/cards/'+str(card)).status_code == 204
