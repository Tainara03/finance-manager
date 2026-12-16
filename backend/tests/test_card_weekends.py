from fastapi.testclient import TestClient
from app.main import app
from app.core.db import Base, engine


def test_card_invoice_weekends():
    Base.metadata.create_all(engine)
    c = TestClient(app)
    card = c.post('/api/cards', json=dict(name='Weekend card', owner='Person', closing_day=20, due_day=1)).json()['id']
    body = dict(description='Card weekend', kind='despesa', person='Person', category='Outros', payment='Crédito', card_id=card, date='2027-04-15', first_invoice='2027-05', amount=3000, installments=3, reference_offset=1)
    result = c.post('/api/transactions', json=body)
    assert result.status_code == 201, result.text
    group = result.json()['installment_group']
    rows = [r for r in c.get('/api/transactions').json() if r['installment_group']==group]
    assert [r['date'] for r in rows] == ['2027-05-01','2027-06-01','2027-07-01']
    assert [r['reference_month'] for r in rows] == ['2027-05','2027-06','2027-07']
    assert c.delete('/api/transactions/'+str(rows[0]['id'])+'?scope=all').status_code==204
    result = c.post('/api/transactions', json={**body,'installments':1})
    assert result.json()['date']=='2027-05-01'
    assert result.json()['reference_month']=='2027-05'
    assert c.delete('/api/transactions/'+str(result.json()['id'])).status_code==204
    assert c.delete('/api/cards/'+str(card)).status_code==204
