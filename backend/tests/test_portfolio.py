from fastapi.testclient import TestClient
from app.main import app

def test_portfolio_events():
    client = TestClient(app)
    client.get('/api/parameters')
    client.post('/api/parameters', json=dict(group='person', name='Pessoa teste patrimônio'))
    body = dict(kind='cofrinho', category='Outros', person='Pessoa teste patrimônio', date='2020-01-01', operation='opening', amount=10000)
    response = client.post('/api/portfolio/events', json=body)
    assert response.status_code == 200
    event_id = response.json()['id']
    try:
        assert client.post('/api/portfolio/events', json=body).status_code == 409
        assert any(e['id'] == event_id for e in client.get('/api/portfolio').json()['events'])
    finally:
        assert client.delete(f'/api/portfolio/events/{event_id}').status_code == 204
