from datetime import date
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.core.db import Session
from app.models.transaction import Transaction, Parameter
from app.models.portfolio import PortfolioEvent, PortfolioGoal

router = APIRouter(prefix='/api/portfolio')
Kind = Literal['cofrinho', 'investimento']

class EventInput(BaseModel):
    kind: Kind
    category: str = Field(min_length=1)
    person: str = Field(min_length=1)
    date: date
    operation: Literal['opening', 'withdrawal', 'adjustment', 'transfer']
    amount: int = Field(ge=-100000000000, le=100000000000)
    description: str = Field(default='', max_length=200)
    destination_kind: Kind | None = None
    destination_category: str | None = None
    destination_person: str | None = None

class GoalInput(BaseModel):
    kind: Kind
    category: str = Field(min_length=1)
    amount: int = Field(gt=0, le=100000000000)

def serialize(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}

def check_parameter(s, group, name):
    if not s.scalar(select(Parameter.id).where(Parameter.group == group, Parameter.name == name)):
        raise HTTPException(422, 'Parâmetro inválido.')

@router.get('')
def portfolio():
    with Session() as s:
        events = [serialize(r) for r in s.scalars(select(PortfolioEvent).order_by(PortfolioEvent.date, PortfolioEvent.id))]
        goals = [serialize(r) for r in s.scalars(select(PortfolioGoal))]
        contributions = []
        for r in s.scalars(select(Transaction).where(Transaction.kind.in_(['cofrinho', 'investimento']))):
            contributions.append(dict(id=r.id, kind=r.kind, category=r.category, person=r.person, date=r.date or r.month+'-01', amount=r.actual or r.planned, description=r.description))
        return dict(events=events, goals=goals, contributions=contributions)

@router.post('/events')
@router.put('/events/{id}')
def save_event(body: EventInput, id: int | None = None):
    if body.date > date.today() or not body.amount or (body.operation != 'adjustment' and body.amount < 0):
        raise HTTPException(422, 'Data ou valor inválido.')
    with Session() as s:
        check_parameter(s, body.kind, body.category)
        check_parameter(s, 'person', body.person)
        data = body.model_dump(mode='json')
        if body.operation == 'transfer':
            check_parameter(s, body.destination_kind, body.destination_category)
            check_parameter(s, 'person', body.destination_person)
            if (body.kind, body.category, body.person) == (body.destination_kind, body.destination_category, body.destination_person):
                raise HTTPException(422, 'Origem e destino devem ser diferentes.')
        else:
            for key in ('destination_kind', 'destination_category', 'destination_person'): data[key] = None
        row = s.get(PortfolioEvent, id) if id else PortfolioEvent()
        if row is None: raise HTTPException(404)
        if body.operation == 'opening':
            q = select(PortfolioEvent.id).where(PortfolioEvent.operation == 'opening', PortfolioEvent.kind == body.kind, PortfolioEvent.category == body.category, PortfolioEvent.person == body.person)
            if id: q = q.where(PortfolioEvent.id != id)
            if s.scalar(q): raise HTTPException(409, 'Já existe saldo inicial para este destino.')
        for key, value in data.items(): setattr(row, key, value)
        s.add(row); s.commit(); return serialize(row)

@router.post('/goals')
def save_goal(body: GoalInput):
    with Session() as s:
        check_parameter(s, body.kind, body.category)
        row = s.scalar(select(PortfolioGoal).where(PortfolioGoal.kind == body.kind, PortfolioGoal.category == body.category)) or PortfolioGoal(kind=body.kind, category=body.category)
        row.amount = body.amount
        s.add(row); s.commit(); return serialize(row)

@router.delete('/events/{id}', status_code=204)
def delete_event(id: int):
    with Session() as s:
        row = s.get(PortfolioEvent, id)
        if not row: raise HTTPException(404)
        s.delete(row); s.commit()

@router.delete('/goals/{id}', status_code=204)
def delete_goal(id: int):
    with Session() as s:
        row = s.get(PortfolioGoal, id)
        if not row: raise HTTPException(404)
        s.delete(row); s.commit()
