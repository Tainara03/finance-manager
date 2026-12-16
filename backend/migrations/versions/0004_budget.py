from alembic import op
import sqlalchemy as sa
revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('budget_plans', sa.Column('month', sa.String, primary_key=True), sa.Column('config', sa.JSON, nullable=False), sa.Column('ongoing', sa.Boolean, nullable=False))

def downgrade():
    op.drop_table('budget_plans')
