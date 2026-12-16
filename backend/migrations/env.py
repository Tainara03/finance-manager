from alembic import context
from app.core.db import Base, engine
from app.models.transaction import Transaction, BudgetPlan
with engine.connect() as connection:
    context.configure(connection=connection,target_metadata=Base.metadata)
    with context.begin_transaction(): context.run_migrations()
