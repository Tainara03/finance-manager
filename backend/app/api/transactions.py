from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from datetime import date
from calendar import monthrange
from uuid import uuid4
from app.core.db import Session
from app.models.transaction import Transaction, Parameter, BudgetPlan
from app.schemas.transaction import Entry, EntryOut
from pydantic import BaseModel, Field
router=APIRouter(prefix='/api')
def reference_month(d, offset):
    year, month = divmod(d.year * 12 + d.month - 1 + offset, 12)
    if not 1 <= year <= 9999: raise HTTPException(422, "Mês de referência inválido")
    return f"{year:04d}-{month+1:02d}"

def out(r):
    d = date.fromisoformat(r.date or r.month+"-01")
    y, m = map(int, r.month.split("-"))
    offset = (y-d.year)*12 + m-d.month
    return dict(id=r.id,description=r.description,kind=r.kind,person=r.person,category=r.category,necessity=r.necessity,subcategory=r.subcategory,payment=r.payment,date=r.date or r.month+'-01',reference_month=r.month,reference_offset=offset,amount=r.actual if r.actual else r.planned,series=r.series)
def assign(r,e,d):
    for k in ['description','kind','person','category','necessity','subcategory','payment']: setattr(r,k,getattr(e,k))
    r.date=d.isoformat(); r.month=reference_month(d,e.reference_offset); r.planned=e.amount; r.actual=e.amount
@router.get('/transactions',response_model=list[EntryOut])
def listing(month:str|None=None, basis: str="reference"):
    with Session() as s:
        q=select(Transaction).order_by(Transaction.date,Transaction.id)
        if month: q=q.where(Transaction.date.startswith(month) if basis=="date" else Transaction.month==month)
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
KINDS = ('receita', 'despesa', 'cofrinho', 'investimento')
DEFAULTS = {
    'person': ['Tainara', 'Namorado'],
    'receita': ['Salário', '13º', 'PLR', 'Férias', 'Bônus', 'Renda extra', 'Restituição'],
    'despesa': ['Moradia', 'Alimentação', 'Transporte', 'Saúde', 'Educação', 'Lazer', 'Compras', 'Pets', 'Assinaturas', 'Impostos'],
    'cofrinho': ['Reserva', 'Carro', 'Viagem', 'Casa'],
    'investimento': ['Aportes', 'Renda fixa', 'Renda variável', 'Previdência'],
    'necessity': ['Essencial', 'Importante', 'Desejo'],
    'payment': ['Pix', 'Crédito', 'Débito', 'Boleto', 'Dinheiro'],
}
SUBCATEGORIES = {'Alimentação': ['Supermercado', 'Delivery', 'Restaurante'], 'Moradia': ['Energia', 'Água', 'Internet', 'IPTU', 'Manutenção'], 'Transporte': ['Combustível', 'Seguro', 'IPVA'], 'Pets': ['Ração', 'Veterinário'], 'Saúde': ['Consultas', 'Exames', 'Farmácia'], 'Compras': ['Roupas', 'Eletrônicos', 'Móveis'], 'Assinaturas': ['Streaming', 'Software']}

def sub_group(kind, category):
    return f'sub:{kind}:{category}'

def seed(s):
    existing = {(p.group, p.name): p for p in s.scalars(select(Parameter))}
    def ensure(group, name):
        if not name: return
        if (group, name) not in existing:
            p = Parameter(group=group, name=name, active=True)
            s.add(p)
            existing[group, name] = p
        elif name == 'Outros':
            existing[group, name].active = True
    # A persistent marker prevents deleted defaults from being recreated.
    if ('system', 'defaults_v3') not in existing:
        for group, names in DEFAULTS.items():
            for name in names: ensure(group, name)
        for t in s.scalars(select(Transaction)):
            ensure('person', t.person)
            ensure(t.kind, t.category)
            if t.kind == 'despesa': ensure('necessity', t.necessity)
        for category, names in SUBCATEGORIES.items():
            for name in names: ensure(sub_group('despesa', category), name)
        ensure('system', 'defaults_v3')
    for group in DEFAULTS: ensure(group, 'Outros')
    for group, name in list(existing):
        if group in KINDS: ensure(sub_group(group, name), 'Outros')
    s.commit()

class Param(BaseModel):
    group: str
    name: str = Field(min_length=1, max_length=100)
    active: bool = True

@router.get('/parameters')
def parameters():
    with Session() as s:
        seed(s)
        return [dict(id=p.id, group=p.group, name=p.name, active=p.active) for p in s.scalars(select(Parameter).where(Parameter.group!='system').order_by(Parameter.group, Parameter.name))]

def valid_group(s, group):
    if group in DEFAULTS: return True
    if not group.startswith('sub:'): return False
    _, kind, category = group.split(':', 2)
    return kind in KINDS and bool(s.scalar(select(Parameter.id).where(Parameter.group==kind, Parameter.name==category, Parameter.active==True)))

@router.post('/parameters')
def add_parameter(p: Param):
    with Session() as s:
        if not valid_group(s, p.group): raise HTTPException(400, 'Grupo inválido')
        if s.scalar(select(Parameter.id).where(Parameter.group==p.group, Parameter.name==p.name)): raise HTTPException(409, 'Já existe')
        s.add(Parameter(**p.model_dump())); s.commit(); seed(s)
        return {'ok': True}

def linked(p):
    if p.group.startswith('sub:'):
        _, kind, category = p.group.split(':', 2)
        return select(Transaction).where(Transaction.kind==kind, Transaction.category==category, Transaction.subcategory==p.name), 'subcategory'
    field = {'person':'person','necessity':'necessity','payment':'payment'}.get(p.group, 'category')
    q = select(Transaction).where(getattr(Transaction, field)==p.name)
    if field == 'category': q = q.where(Transaction.kind==p.group)
    return q, field

def budget_reference(s, p):
    for plan in s.scalars(select(BudgetPlan)):
        plans = plan.config.get('plans', {})
        if p.group == 'person' and 'person:'+p.name in plans: return True
        if p.group in ('cofrinho', 'investimento'):
            field = 'savings_split' if p.group == 'cofrinho' else 'investments_split'
            if any(p.name in rule.get(field, {}) for rules in plans.values() for rule in rules): return True
    return False

@router.put('/parameters/{id}')
def change_parameter(id: int, p: Param):
    with Session() as s:
        r = s.get(Parameter, id)
        if not r or r.group=='system': raise HTTPException(404)
        if r.name=='Outros': raise HTTPException(400, 'Parâmetro protegido')
        if p.group!=r.group: raise HTTPException(400)
        if p.name!=r.name and budget_reference(s,r): raise HTTPException(409,'Parâmetro usado em planejamento. Desative-o ou ajuste o planejamento.')
        if s.scalar(select(Parameter.id).where(Parameter.group==p.group, Parameter.name==p.name, Parameter.id!=id)): raise HTTPException(409)
        q, field = linked(r)
        for t in s.scalars(q): setattr(t, field, p.name)
        if r.group in KINDS and r.name!=p.name:
            for child in s.scalars(select(Parameter).where(Parameter.group==sub_group(r.group,r.name))): child.group=sub_group(r.group,p.name)
        r.name=p.name; r.active=p.active; s.commit(); return {'ok':True}

@router.delete('/parameters/{id}', status_code=204)
def delete_parameter(id: int):
    with Session() as s:
        p=s.get(Parameter,id)
        if not p or p.group=='system': raise HTTPException(404)
        if p.name=='Outros': raise HTTPException(400,'Parâmetro protegido')
        if budget_reference(s,p): raise HTTPException(409,'Parâmetro usado em planejamento.')
        q,_=linked(p)
        if s.scalar(q.limit(1)) is not None: raise HTTPException(409,'Parâmetro em uso. Desative-o para preservar o histórico.')
        if p.group in KINDS:
            for child in s.scalars(select(Parameter).where(Parameter.group==sub_group(p.group,p.name))): s.delete(child)
        s.delete(p); s.commit()
