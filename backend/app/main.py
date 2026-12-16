from fastapi import FastAPI
from app.api.transactions import router
app=FastAPI(title='Finance Manager')
app.include_router(router)
@app.get('/api/health')
def health(): return {'status':'ok'}
