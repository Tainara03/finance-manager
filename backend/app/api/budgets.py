from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from app.core.db import Session
from app.models.transaction import BudgetPlan

router = APIRouter(prefix='/api/budgets')

class Rule(BaseModel):
    minimum: float = Field(ge=0)
    savings: float = Field(ge=0, le=100)
    investments: float = Field(ge=0, le=100)
    savings_split: dict[str, float] = Field(default_factory=dict)
    investments_split: dict[str, float] = Field(default_factory=dict)

    @model_validator(mode='after')
    def validate_totals(self):
        if self.savings + self.investments > 100:
            raise ValueError('Percentuais excedem 100%')
        for split in (self.savings_split, self.investments_split):
            if any(not 0 <= v <= 100 for v in split.values()) or sum(split.values()) > 100.000001:
                raise ValueError('Distribuição interna inválida')
        return self

class Destination(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    kind: Literal['despesa', 'cofrinho', 'investimento']
    category: str = ''
    method: Literal['percent', 'fixed', 'remaining'] = 'percent'
    value: float = Field(ge=0)

class Config(BaseModel):
    mode: Literal['joint', 'individual'] = 'joint'
    plans: dict[str, list[Rule]] = Field(default_factory=dict)
    ongoing: bool = True
    destinations: dict[str, list[Destination]] = Field(default_factory=dict)

    @model_validator(mode='after')
    def validate_rules(self):
        for destinations in self.destinations.values():
            if sum(d.value for d in destinations if d.method == 'percent') > 100 or sum(d.method == 'remaining' for d in destinations) > 1:
                raise ValueError('Distribuição inválida')
            for i, d in enumerate(destinations):
                if any(d.kind == other.kind and (not d.category or not other.category or d.category == other.category) for other in destinations[:i]):
                    raise ValueError('Categorias sobrepostas')
        for rules in self.plans.values():
            mins = [r.minimum for r in rules]
            if not mins or 0 not in mins or len(set(mins)) != len(mins):
                raise ValueError('Cada plano precisa de uma faixa inicial zero e limites distintos')
        return self

@router.get('/{month}')
def get_budget(month: str):
    with Session() as s:
        row = s.get(BudgetPlan, month) or s.scalar(select(BudgetPlan).where(BudgetPlan.month < month, BudgetPlan.ongoing == True).order_by(BudgetPlan.month.desc()).limit(1))
        return {**row.config, 'ongoing': row.ongoing} if row else Config().model_dump()

@router.put('/{month}')
def save_budget(month: str, config: Config):
    from datetime import date
    try:
        if date.fromisoformat(month+'-01').isoformat()[:7] != month: raise ValueError()
    except ValueError:
        raise HTTPException(400, 'Mês inválido')
    with Session() as s:
        row = s.get(BudgetPlan, month)
        if not row:
            row = BudgetPlan(month=month); s.add(row)
        row.config = config.model_dump(exclude={'ongoing'}); row.ongoing = config.ongoing
        s.commit()
    return config
