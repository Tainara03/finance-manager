from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base
class Transaction(Base):
    __tablename__ = 'transactions'
    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str]
    kind: Mapped[str]
    person: Mapped[str]
    category: Mapped[str]
    necessity: Mapped[str]
    month: Mapped[str]
    planned: Mapped[int]
    actual: Mapped[int]
    date: Mapped[str | None]
    subcategory: Mapped[str] = mapped_column(default="")
    payment: Mapped[str | None] = mapped_column()
    series: Mapped[str | None]
    card_id: Mapped[int | None]
    installment_group: Mapped[str | None]
    installment_number: Mapped[int | None]
    installment_count: Mapped[int | None]
    purchase_date: Mapped[str | None]
class Card(Base):
    __tablename__ = 'cards'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    owner: Mapped[str]
    closing_day: Mapped[int]
    due_day: Mapped[int]
    active: Mapped[bool] = mapped_column(default=True)
class Parameter(Base):
    __tablename__='parameters'
    id: Mapped[int]=mapped_column(primary_key=True)
    group: Mapped[str]
    name: Mapped[str]
    active: Mapped[bool]=mapped_column(default=True)

from sqlalchemy import JSON
class BudgetPlan(Base):
    __tablename__ = 'budget_plans'
    month: Mapped[str] = mapped_column(primary_key=True)
    config: Mapped[dict] = mapped_column(JSON)
    ongoing: Mapped[bool]

class Recurrence(Base):
    __tablename__ = 'recurrences'
    id: Mapped[str] = mapped_column(primary_key=True)
    config: Mapped[dict] = mapped_column(JSON)
    generated: Mapped[int]
    active: Mapped[bool]
    ended_on: Mapped[str | None] = mapped_column(default=None)
