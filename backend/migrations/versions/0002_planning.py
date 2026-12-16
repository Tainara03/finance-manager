from alembic import op
import sqlalchemy as sa
revision='0002'
down_revision='0001'
branch_labels=None
depends_on=None
def upgrade():
    op.add_column('transactions',sa.Column('date',sa.String,nullable=True))
    op.add_column('transactions',sa.Column('series',sa.String,nullable=True))
    op.execute("UPDATE transactions SET date=month || '-01'")
    op.create_table('parameters',sa.Column('id',sa.Integer,primary_key=True),sa.Column('group',sa.String,nullable=False),sa.Column('name',sa.String,nullable=False),sa.Column('active',sa.Boolean,nullable=False),sa.UniqueConstraint('group','name'))
def downgrade():
    op.drop_table('parameters')
    with op.batch_alter_table('transactions') as b:
        b.drop_column('series'); b.drop_column('date')
