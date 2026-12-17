from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from datetime import date, timedelta
from calendar import monthrange
from uuid import uuid4
from app.core.db import Session
from app.models.transaction import Transaction, Parameter, BudgetPlan, Recurrence, Card
from app.schemas.transaction import Entry, EntryOut
from app.models.portfolio import PortfolioEvent, PortfolioGoal
from sqlalchemy import or_, and_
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
    return dict(id=r.id,description=r.description,kind=r.kind,person=r.person,category=r.category,necessity=r.necessity,subcategory=r.subcategory,payment=r.payment,date=r.date or r.month+'-01',reference_month=r.month,reference_offset=offset,amount=r.actual if r.actual else r.planned,series=r.series,card_id=r.card_id,installment_group=r.installment_group,installment_number=r.installment_number,installment_count=r.installment_count,purchase_date=r.purchase_date)
def assign(r,e,d):
    for k in ['description','kind','person','category','necessity','subcategory','payment']: setattr(r,k,getattr(e,k))
    r.card_id=e.card_id if e.kind in ("despesa", "estorno") and e.payment=="Crédito" else None
    r.date=d.isoformat(); r.month=reference_month(d,e.reference_offset); r.planned=e.amount; r.actual=e.amount
def occurrence(entry, i):
    y,m=divmod(entry.date.year*12+entry.date.month-1+i*(12 if entry.repeat=='yearly' else 1),12)
    return date(y,m+1,min(entry.date.day,monthrange(y,m+1)[1]))

def income_business_date(entry, scheduled):
    if entry.kind == 'receita' and entry.repeat != 'none' and scheduled.weekday() >= 5:
        return scheduled - timedelta(days=scheduled.weekday() - 4)
    return scheduled


def assign_occurrence(row, entry, scheduled):
    assign(row, entry, income_business_date(entry, scheduled))
    row.month = reference_month(scheduled, entry.reference_offset)


def invoice_date(card, purchase, month=None):
    if month:
        y,m=map(int,month.split('-'))
    else:
        offset=int(purchase.day>=min(card.closing_day,monthrange(purchase.year,purchase.month)[1]))+int(card.due_day<=card.closing_day)
        y,m0=divmod(purchase.year*12+purchase.month-1+offset,12); m=m0+1
    return date(y,m,min(card.due_day,monthrange(y,m)[1]))

def assign_invoice(row, entry, due):
    assign(row, entry, due)
    row.month = due.strftime('%Y-%m')


def validate_card(s,e,existing=None):
    if e.card_id is not None:
        card=s.get(Card,e.card_id)
        if not card or (not card.active and e.card_id!=existing): raise HTTPException(422,'Cartão inválido ou inativo')
        if e.kind not in ('despesa','estorno') or e.payment!='Crédito': raise HTTPException(422,'Cartão exige despesa no crédito')
        return card
    if e.kind=='despesa' and e.payment=='Crédito' and e.installments>1: raise HTTPException(422,'Selecione um cartão')

def validate_rule(entry):
    if entry.repeat!='none' and entry.end_mode=='date' and (not entry.end_date or entry.end_date<entry.date):
        raise HTTPException(422,'Data de término inválida')

def extend(s, rule, horizon):
    if not rule.active: return
    e=Entry.model_validate(rule.config)
    while rule.generated<120000:
        if e.end_mode=='count' and rule.generated>=e.count: break
        try: d=occurrence(e,rule.generated)
        except ValueError: break
        if e.end_mode=='date' and d>e.end_date: break
        if d>horizon and rule.generated>0 and e.end_mode!='count': break
        r=Transaction(series=rule.id); assign_occurrence(r,e,d)
        if e.card_id:
            card=s.get(Card,e.card_id)
            if card:
                r.purchase_date=d.isoformat(); due=invoice_date(card,d); assign_invoice(r,e,due)
        s.add(r); rule.generated+=1

def horizon_for(month=None):
    today=date.today(); y=min(9999,today.year+2)
    horizon=date(y,12,31)
    if month:
        try: horizon=max(horizon,date.fromisoformat(month+'-01').replace(day=monthrange(int(month[:4]),int(month[5:7]))[1]))
        except ValueError: raise HTTPException(422,'Mês inválido')
    return horizon

def enriched(s,r):
    result=out(r)
    rule=s.get(Recurrence,r.series) if r.series else None
    if rule and rule.active:
        e=Entry.model_validate(rule.config)
        result.update(repeat=e.repeat,count=max(1,e.count-sum(1 for i in range(min(rule.generated,e.count)) if income_business_date(e, occurrence(e,i)).isoformat()<r.date)) if e.end_mode=='count' else e.count,end_mode=e.end_mode,end_date=e.end_date.isoformat() if e.end_date else None)
    elif r.series and not rule:
        rows=list(s.scalars(select(Transaction).where(Transaction.series==r.series,Transaction.date>=r.date).order_by(Transaction.date)))
        result.update(repeat='yearly' if len(rows)>1 and int(rows[1].date[:4])-int(rows[0].date[:4])==1 and rows[1].date[5:7]==rows[0].date[5:7] else 'monthly',count=len(rows))
    return result

@router.get('/transactions',response_model=list[EntryOut])
def listing(month:str|None=None, basis:str='reference', through:str|None=None):
    with Session() as s:
        for rule in s.scalars(select(Recurrence).where(Recurrence.active==True)):
            extend(s,rule,horizon_for(through or month))
        s.commit()
        q=select(Transaction).order_by(Transaction.date,Transaction.id)
        if month: q=q.where(Transaction.date.startswith(month) if basis=='date' else Transaction.month==month)
        return [enriched(s,r) for r in s.scalars(q)]

def generation_finished(rule):
    e = Entry.model_validate(rule.config)
    return (e.end_mode == 'count' and rule.generated >= e.count) or (e.end_mode == 'date' and e.end_date is not None and occurrence(e, rule.generated) > e.end_date)


def recurrence_status(rule, rows, today):
    if not rule.active:
        return 'encerrada'
    e = Entry.model_validate(rule.config)
    if e.end_mode == 'never':
        return 'ativa'
    end = occurrence(e, e.count - 1) if e.end_mode == 'count' else e.end_date
    if end is not None and today >= end and generation_finished(rule) and not any(r.date > today.isoformat() for r in rows):
        return 'concluida'
    return 'ativa'


def prune_orphans(s):
    for rule in list(s.scalars(select(Recurrence))):
        if rule.active and generation_finished(rule) and not s.scalar(select(Transaction.id).where(Transaction.series == rule.id).limit(1)):
            s.delete(rule)
    s.flush()


@router.get('/recurrences')
def recurrences():
    with Session() as s:
        prune_orphans(s)
        result = []
        for rule in s.scalars(select(Recurrence)):
            rows = list(s.scalars(select(Transaction).where(Transaction.series == rule.id).order_by(Transaction.date)))
            future = [r for r in rows if r.date > date.today().isoformat()]
            status = recurrence_status(rule, rows, date.today())
            result.append({**rule.config, 'rule_id': rule.id, 'status': status, 'generated': rule.generated, 'ended_on': rule.ended_on, 'next_id': future[0].id if future else None, 'next_date': future[0].date if future else None})
        s.commit()
        return result


@router.delete('/recurrences/{id}', status_code=204)
def manage_recurrence(id: str, scope: str = 'end'):
    with Session() as s:
        rule = s.get(Recurrence, id)
        if not rule: raise HTTPException(404, 'Recorrência não encontrada')
        if scope not in ('end', 'all'): raise HTTPException(422, 'Escopo inválido')
        rows = list(s.scalars(select(Transaction).where(Transaction.series == id)))
        for row in rows:
            if scope == 'all' or (scope == 'end' and row.date > date.today().isoformat()): s.delete(row)
        if scope == 'end':
            rule.active = False
            rule.ended_on = rule.ended_on or date.today().isoformat()
        else: s.delete(rule)
        s.commit()


@router.post('/transactions',response_model=EntryOut,status_code=201)
def create(entry:Entry):
    validate_rule(entry)
    with Session() as s:
        card=validate_card(s,entry)
        if entry.first_installment>entry.installments: raise HTTPException(422,'Parcela inicial inválida')
        if entry.installments>1 and entry.repeat!='none': raise HTTPException(422,'Parcelamento e recorrência são alternativas')
        if (card or entry.installments>1) and entry.repeat=='none':
            first=invoice_date(card,entry.date,entry.first_invoice) if card else entry.date
            if card and not entry.first_invoice and entry.first_installment > 1:
                first=invoice_date(card,entry.date,reference_month(first,entry.first_installment-1))
            if first<entry.date: raise HTTPException(422,'Fatura anterior à compra')
            group=str(uuid4()) if entry.installments>1 else None
            for i in range(entry.first_installment-1,entry.installments):
                y,m=divmod(first.year*12+first.month-1+i-entry.first_installment+1,12)
                due=date(y,m+1,min(card.due_day if card else first.day,monthrange(y,m+1)[1]))
                row=Transaction(); (assign_invoice if card else assign)(row,entry,due); row.purchase_date=entry.date.isoformat(); row.installment_group=group
                row.installment_number=i+1 if group else None; row.installment_count=entry.installments if group else None
                row.planned=row.actual=entry.amount//entry.installments+int(i<entry.amount%entry.installments)
                s.add(row)
                if i==entry.first_installment-1: r=row
        elif entry.repeat=='none':
            r=Transaction(); assign(r,entry,entry.date); s.add(r)
        else:
            rule=Recurrence(id=str(uuid4()),config=entry.model_dump(mode='json'),generated=0,active=True); s.add(rule)
            extend(s,rule,horizon_for()); s.flush()
            r=s.scalar(select(Transaction).where(Transaction.series==rule.id).order_by(Transaction.date).limit(1))
        s.commit(); return enriched(s,r)

@router.put('/transactions/{id}',response_model=EntryOut)
def update(id:int,entry:Entry,scope:str='one'):
    validate_rule(entry)
    with Session() as s:
        r=s.get(Transaction,id)
        if not r: raise HTTPException(404)
        card=validate_card(s,entry,r.card_id)
        if r.installment_group:
            if entry.kind != "despesa": raise HTTPException(422, "Parcela existente deve permanecer como despesa")
            if entry.repeat!='none': raise HTTPException(422,'Parcela não pode virar recorrência')
            if scope=='future':
                for other in s.scalars(select(Transaction).where(Transaction.installment_group==r.installment_group,Transaction.installment_number>r.installment_number)):
                    base = date.fromisoformat(r.month+'-01') if card and entry.date.isoformat()==r.date else entry.date
                    y,m=divmod(base.year*12+base.month-1+other.installment_number-r.installment_number,12)
                    (assign_invoice if card else assign)(other,entry,date(y,m+1,min(card.due_day if card else entry.date.day,monthrange(y,m+1)[1])))
            if card:
                base = date.fromisoformat(r.month+'-01') if entry.date.isoformat()==r.date else entry.date
                assign_invoice(r,entry,invoice_date(card,base,base.strftime('%Y-%m')))
            else: assign(r,entry,entry.date)
            s.commit(); return enriched(s,r)
        if scope=='future':
            if r.series:
                old=s.get(Recurrence,r.series)
                if old:
                    original = Entry.model_validate(old.config)
                    if card and r.purchase_date and entry.date.isoformat() == r.date:
                        entry.date = date.fromisoformat(r.purchase_date)
                    if original.kind == 'receita' and entry.kind == 'receita' and entry.repeat != 'none' and entry.date.isoformat() == r.date:
                        for i in range(old.generated):
                            scheduled = occurrence(original, i)
                            if income_business_date(original, scheduled).isoformat() == r.date:
                                if entry.reference_offset == out(r)['reference_offset']:
                                    entry.reference_offset = original.reference_offset
                                entry.date = scheduled
                                break
                    old.active=False
                    old.ended_on=date.today().isoformat()
                for other in s.scalars(select(Transaction).where(Transaction.series==r.series,Transaction.date>=r.date)):
                    if other.id!=id: s.delete(other)
            r.series=None
            if entry.repeat!='none':
                rule=Recurrence(id=str(uuid4()),config=entry.model_dump(mode='json'),generated=1,active=True); s.add(rule); r.series=rule.id
                extend(s,rule,horizon_for())
        if scope == "future" and entry.repeat != "none":
            assign_occurrence(r, entry, entry.date)
            if card:
                r.purchase_date=entry.date.isoformat()
                assign_invoice(r,entry,invoice_date(card,entry.date))
        else:
            if card:
                base = date.fromisoformat(r.month+'-01') if entry.date.isoformat()==r.date else entry.date
                assign_invoice(r,entry,invoice_date(card,base,base.strftime('%Y-%m')))
            else: assign(r,entry,entry.date)
        s.commit(); return enriched(s,r)

@router.delete('/transactions/{id}',status_code=204)
def delete(id:int,scope:str='one'):
    with Session() as s:
        r=s.get(Transaction,id)
        if not r: raise HTTPException(404)
        if scope not in ('one','future','all'): raise HTTPException(422,'Escopo inválido')
        if scope!='one' and r.series:
            rule=s.get(Recurrence,r.series)
            if rule:
                if scope=='all': s.delete(rule)
                else:
                    rule.active=False
                    rule.ended_on=date.today().isoformat()
            q=select(Transaction).where(Transaction.series==r.series)
            if scope=='future': q=q.where(Transaction.date>=r.date)
            for other in s.scalars(q): s.delete(other)
        elif scope!='one' and r.installment_group:
            q=select(Transaction).where(Transaction.installment_group==r.installment_group)
            if scope=='future': q=q.where(Transaction.installment_number>=r.installment_number)
            for other in s.scalars(q): s.delete(other)
        else: s.delete(r)
        s.flush(); prune_orphans(s); s.commit()

KINDS = ('receita', 'despesa', 'cofrinho', 'investimento')
DEFAULTS = {
    'person': [],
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
        elif name == 'Outros' and group != 'person':
            existing[group, name].active = True
    # A persistent marker prevents deleted defaults from being recreated.
    if ('system', 'defaults_v3') not in existing:
        for group, names in DEFAULTS.items():
            for name in names: ensure(group, name)
        for t in s.scalars(select(Transaction)):
            ensure('person', t.person)
            ensure('despesa' if t.kind == 'estorno' else t.kind, t.category)
            if t.kind in ('despesa','estorno'): ensure('necessity', t.necessity)
        for category, names in SUBCATEGORIES.items():
            for name in names: ensure(sub_group('despesa', category), name)
        ensure('system', 'defaults_v3')
    for group in DEFAULTS:
        if group != 'person': ensure(group, 'Outros')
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
        return select(Transaction).where(Transaction.kind.in_([kind, "estorno"] if kind == "despesa" else [kind]), Transaction.category==category, Transaction.subcategory==p.name), 'subcategory'
    field = {'person':'person','necessity':'necessity','payment':'payment'}.get(p.group, 'category')
    q = select(Transaction).where(getattr(Transaction, field)==p.name)
    if field == 'category': q = q.where(Transaction.kind.in_([p.group, "estorno"] if p.group == "despesa" else [p.group]))
    if field == "payment": q = q.where(Transaction.kind.in_(["despesa","estorno"]))
    return q, field

def portfolio_reference(s, p):
    if p.group == 'person':
        return s.scalar(select(PortfolioEvent.id).where(or_(PortfolioEvent.person == p.name, PortfolioEvent.destination_person == p.name)).limit(1)) is not None
    if p.group in ('cofrinho', 'investimento'):
        return (s.scalar(select(PortfolioEvent.id).where(or_(and_(PortfolioEvent.kind == p.group, PortfolioEvent.category == p.name), and_(PortfolioEvent.destination_kind == p.group, PortfolioEvent.destination_category == p.name))).limit(1)) is not None or s.scalar(select(PortfolioGoal.id).where(PortfolioGoal.kind == p.group, PortfolioGoal.category == p.name).limit(1)) is not None)
    return False

def budget_reference(s, p):
    for plan in s.scalars(select(BudgetPlan)):
        plans = plan.config.get('plans', {})
        if p.group == "person":
            key = "person:" + p.name
            if plan.config.get("destinations", {}).get(key): return True
            if any(rule.get("savings") or rule.get("investments") or rule.get("savings_split") or rule.get("investments_split") for rule in plans.get(key, [])): return True
        if p.group in ('cofrinho', 'investimento'):
            field = 'savings_split' if p.group == 'cofrinho' else 'investments_split'
            if any(p.name in rule.get(field, {}) for rules in plans.values() for rule in rules): return True
    return False

@router.put('/parameters/{id}')
def change_parameter(id: int, p: Param):
    with Session() as s:
        r = s.get(Parameter, id)
        if not r or r.group=='system': raise HTTPException(404)
        if r.name=='Outros' and r.group!='person': raise HTTPException(400, 'Parâmetro protegido')
        if p.group!=r.group: raise HTTPException(400)
        if p.name!=r.name and r.group=='person':
            for card in s.scalars(select(Card).where(Card.owner==r.name)): card.owner=p.name
            for rule in s.scalars(select(Recurrence)):
                if rule.config.get('person')==r.name: rule.config={**rule.config, 'person':p.name}
        if p.name!=r.name and portfolio_reference(s,r): raise HTTPException(409,'Parâmetro usado no patrimônio.')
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
        if p.name=='Outros' and p.group!='person': raise HTTPException(400,'Parâmetro protegido')
        prune_orphans(s)
        if p.group == 'person':
            owners = list(s.scalars(select(Card).where(Card.owner == p.name)))
            rules = [r for r in s.scalars(select(Recurrence)) if r.config.get('person') == p.name]
            references = [f'Cartão: {c.name}' for c in owners] + [f'Recorrência: {r.config.get("description", r.id)}' for r in rules]
            if references: raise HTTPException(409, 'Responsável em uso: ' + '; '.join(references))
        if portfolio_reference(s,p): raise HTTPException(409,'Parâmetro usado no patrimônio.')
        if budget_reference(s,p): raise HTTPException(409,'Parâmetro usado em planejamento.')
        q,_=linked(p)
        if s.scalar(q.limit(1)) is not None: raise HTTPException(409,'Parâmetro em uso. Desative-o para preservar o histórico.')
        if p.group in KINDS:
            for child in s.scalars(select(Parameter).where(Parameter.group==sub_group(p.group,p.name))): s.delete(child)
        if p.group == "person":
            key = "person:" + p.name
            for plan in s.scalars(select(BudgetPlan)):
                config = dict(plan.config)
                for field in ("plans", "destinations"):
                    config[field] = {k:v for k,v in config.get(field, {}).items() if k != key}
                plan.config = config
        s.delete(p); s.commit()

class CardInput(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    owner:str=Field(min_length=1,max_length=100)
    closing_day:int=Field(ge=1,le=31)
    due_day:int=Field(ge=1,le=31)
    active:bool=True

@router.get('/cards')
def cards():
    with Session() as s:
        return [dict(id=c.id,**CardInput.model_validate(c,from_attributes=True).model_dump()) for c in s.scalars(select(Card).order_by(Card.name))]

@router.post('/cards',status_code=201)
def add_card(card:CardInput):
    with Session() as s:
        c=Card(**card.model_dump()); s.add(c); s.commit(); return {'id':c.id}

@router.put('/cards/{id}')
def update_card(id:int,card:CardInput):
    with Session() as s:
        c=s.get(Card,id)
        if not c: raise HTTPException(404)
        for k,v in card.model_dump().items(): setattr(c,k,v)
        s.commit(); return {'ok':True}


@router.delete('/cards/{id}', status_code=204)
def delete_card(id: int):
    with Session() as s:
        card = s.get(Card, id)
        if not card: raise HTTPException(404, 'Cartão não encontrado')
        if s.scalar(select(Transaction.id).where(Transaction.card_id == id).limit(1)) is not None:
            raise HTTPException(409, 'Cartão em uso em lançamentos. Desative-o para preservar o histórico.')
        if any(r.config.get('card_id') == id for r in s.scalars(select(Recurrence))):
            raise HTTPException(409, 'Cartão em uso em recorrências ativas. Desative-o para preservar o histórico.')
        s.delete(card); s.commit()
