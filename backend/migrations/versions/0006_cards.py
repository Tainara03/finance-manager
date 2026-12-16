from alembic import op
import sqlalchemy as sa
revision='0006'
down_revision='0005'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('cards',sa.Column('id',sa.Integer,primary_key=True),sa.Column('name',sa.String,nullable=False),sa.Column('owner',sa.String,nullable=False),sa.Column('closing_day',sa.Integer,nullable=False),sa.Column('due_day',sa.Integer,nullable=False),sa.Column('active',sa.Boolean,nullable=False))
    for name,kind in [('card_id',sa.Integer),('installment_group',sa.String),('installment_number',sa.Integer),('installment_count',sa.Integer),('purchase_date',sa.String)]:
        op.add_column('transactions',sa.Column(name,kind,nullable=True))

def downgrade():
    with op.batch_alter_table('transactions') as batch:
        for name in ['card_id','installment_group','installment_number','installment_count','purchase_date']: batch.drop_column(name)
    op.drop_table('cards')
