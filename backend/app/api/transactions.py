from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from datetime import date
from calendar import monthrange
from uuid import uuid4
from app.core.db import Session
from app.models.transaction import Transaction, Parameter
from app.schemas.transaction import Entry, EntryOut
from pydantic import BaseModel, Field
router=APIRouter(prefix='/api')
def out(r):
    return dict(id=r.id,description=r.description,kind=r.kind,person=r.person,category=r.category,necessity=r.necessity,date=r.date or r.month+'-01',amount=r.actual if r.actual else r.planned,series=r.series)
def assign(r,e,d):
    for k in ['description','kind','person','category','necessity']: setattr(r,k,getattr(e,k))
    r.date=d.isoformat(); r.month=r.date[:7]; r.planned=e.amount; r.actual=e.amount
@router.get('/transactions',response_model=list[EntryOut])
def listing(month:str|None=None):
    with Session() as s:
        q=select(Transaction).order_by(Transaction.date,Transaction.id)
        if month: q=q.where(Transaction.month==month)
        return [out(r) for r in s.scalars(q)]
@router.post('/transactions',response_model=EntryOut,status_code=201)
def create(entry:Entry):
    with Session() as s:
        n=1 if entry.repeat=='none' else entry.count
        series=str(uuid4()) if n>1 else None
        rows=[]
        for i in range(n):
            m=entry.date.year*12+entry.date.month-1+i*(12 if entry.repeat=='yearly' else 1)
            y,m=divmod(m,12); m+=1
            d=date(y,m,min(entry.date.day,monthrange(y,m)[1]))
            r=Transaction(series=series); assign(r,entry,d); s.add(r); rows.append(r)
        s.commit(); return out(rows[0])
@router.put('/transactions/{id}',response_model=EntryOut)
def update(id:int,entry:Entry,scope:str='one'):
    with Session() as s:
        r=s.get(Transaction,id)
        if not r: raise HTTPException(404)
        if scope=='future' and r.series:
            for other in s.scalars(select(Transaction).where(Transaction.series==r.series,Transaction.date>=r.date)):
                if other.id!=id: assign(other,entry,date.fromisoformat(other.date))
        assign(r,entry,entry.date); s.commit(); return out(r)
@router.delete('/transactions/{id}',status_code=204)
def delete(id:int,scope:str='one'):
    with Session() as s:
        r=s.get(Transaction,id)
        if not r: raise HTTPException(404)
        if scope=='future' and r.series:
            for other in s.scalars(select(Transaction).where(Transaction.series==r.series,Transaction.date>=r.date)): s.delete(other)
        else: s.delete(r)
        s.commit()
DEFAULTS={'person':['Tainara','Namorado'],'receita':['Salário','13º','PLR','Férias','Renda extra','Outros'],'despesa':['Moradia','Alimentação','Transporte','Saúde','Educação','Lazer','Compras','Pets','Assinaturas','Impostos','Outros'],'cofrinho':['Reserva','Carro','Viagem'],'investimento':['Aportes'],'necessity':['Essencial','Importante','Desejo']}
class Param(BaseModel):
    group:str
    name:str=Field(min_length=1,max_length=100)
    active:bool=True
@router.get('/parameters')
def parameters():
    with Session() as s:
        if not s.scalar(select(Parameter.id).limit(1)):
            values={k:set(v) for k,v in DEFAULTS.items()}
            for r in s.scalars(select(Transaction)):
                values['person'].add(r.person); values.setdefault(r.kind,set()).add(r.category); values['necessity'].add(r.necessity)
            for k,vs in values.items():
                for v in vs:
                    if v: s.add(Parameter(group=k,name=v,active=True))
            s.commit()
        return [dict(id=p.id,group=p.group,name=p.name,active=p.active) for p in s.scalars(select(Parameter).order_by(Parameter.group,Parameter.name))]
@router.post('/parameters')
def add_parameter(p:Param):
    with Session() as s:
        if p.group not in DEFAULTS: raise HTTPException(400,'Grupo inválido')
        if s.scalar(select(Parameter).where(Parameter.group==p.group,Parameter.name==p.name)): raise HTTPException(409,'Já existe')
        s.add(Parameter(**p.model_dump())); s.commit(); return {'ok':True}
@router.put('/parameters/{id}')
def change_parameter(id:int,p:Param):
    with Session() as s:
        r=s.get(Parameter,id)
        if not r: raise HTTPException(404)
        if p.group!=r.group: raise HTTPException(400)
        if s.scalar(select(Parameter).where(Parameter.group==p.group,Parameter.name==p.name,Parameter.id!=id)): raise HTTPException(409)
        field='person' if r.group=='person' else 'necessity' if r.group=='necessity' else 'category'
        q=select(Transaction).where(getattr(Transaction,field)==r.name)
        if field=='category': q=q.where(Transaction.kind==r.group)
        for t in s.scalars(q): setattr(t,field,p.name)
        r.name=p.name; r.active=p.active; s.commit(); return {'ok':True}
