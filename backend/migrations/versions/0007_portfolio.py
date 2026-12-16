from alembic import op
from app.models.portfolio import PortfolioEvent, PortfolioGoal
revision = '0007'
down_revision = '0006'
branch_labels = None
depends_on = None

def upgrade():
    PortfolioEvent.__table__.create(op.get_bind())
    PortfolioGoal.__table__.create(op.get_bind())

def downgrade():
    op.drop_table('portfolio_goals')
    op.drop_table('portfolio_events')
