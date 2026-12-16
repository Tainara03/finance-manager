from fastapi.testclient import TestClient
from app.main import app

def test_optional_other_person():
    c = TestClient(app)
    def people():
        return [p for p in c.get('/api/parameters').json() if p['group'] == 'person']
    assert not any(p['name'] == 'Outros' for p in people())
    body = dict(group='person', name='Outros', active=True)
    assert c.post('/api/parameters', json=body).status_code == 200
    p = next(p for p in people() if p['name'] == 'Outros')
    url = f"/api/parameters/{p['id']}"
    assert c.put(url, json={**body, 'active':False}).status_code == 200
    assert not next(p for p in people() if p['name']=='Outros')['active']
    assert c.put(url, json={**body, 'name':'Pessoa alternativa'}).status_code == 200
    assert c.delete(url).status_code == 204
    assert not any(p['name'] in ('Outros','Pessoa alternativa') for p in people())
    other = next(p for p in c.get('/api/parameters').json() if p['group']=='despesa' and p['name']=='Outros')
    assert c.delete(f"/api/parameters/{other['id']}").status_code == 400
