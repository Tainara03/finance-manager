from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.db import Session
from app.models.transaction import Transaction
from app.schemas.transaction import Entry, EntryOut
router = APIRouter(prefix='/api/transactions')
@router.get('',response_model=list[EntryOut])
def listing(month: str):
    with Session() as s: return list(s.scalars(select(Transaction).where(Transaction.month==month).order_by(Transaction.id.desc())))
@router.post('',response_model=EntryOut,status_code=201)
def create(entry: Entry):
    with Session() as s:
        row=Transaction(**entry.model_dump()); s.add(row); s.commit(); s.refresh(row); return row
@router.put('/{id}',response_model=EntryOut)
def update(id:int,entry:Entry):
    with Session() as s:
        row=s.get(Transaction,id)
        if not row: raise HTTPException(404)
        for k,v in entry.model_dump().items(): setattr(row,k,v)
        s.commit(); s.refresh(row); return row
@router.delete('/{id}',status_code=204)
def delete(id:int):
    with Session() as s:
        row=s.get(Transaction,id)
        if not row: raise HTTPException(404)
        s.delete(row); s.commit()
