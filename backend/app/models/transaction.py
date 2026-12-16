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
