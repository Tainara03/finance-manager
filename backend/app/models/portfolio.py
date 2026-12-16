from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base

class PortfolioEvent(Base):
    __tablename__ = 'portfolio_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str]
    category: Mapped[str]
    person: Mapped[str]
    date: Mapped[str]
    operation: Mapped[str]
    amount: Mapped[int]
    description: Mapped[str]
    destination_kind: Mapped[str | None]
    destination_category: Mapped[str | None]
    destination_person: Mapped[str | None]

class PortfolioGoal(Base):
    __tablename__ = 'portfolio_goals'
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str]
    category: Mapped[str]
    amount: Mapped[int]
