from alembic import op
import sqlalchemy as sa
revision='0001'
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table('transactions',sa.Column('id',sa.Integer,primary_key=True),*[sa.Column(k,sa.String,nullable=False) for k in ['description','kind','person','category','necessity','month']],sa.Column('planned',sa.Integer,nullable=False),sa.Column('actual',sa.Integer,nullable=False))
def downgrade(): op.drop_table('transactions')
