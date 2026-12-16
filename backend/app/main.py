from fastapi import FastAPI
from app.api.transactions import router
app=FastAPI(title='Finance Manager')
app.include_router(router)
from app.api.budgets import router as budgets_router
app.include_router(budgets_router)
@app.get('/api/health')
def health(): return {'status':'ok'}
from app.api.portfolio import router as portfolio_router
app.include_router(portfolio_router)
