from alembic import op
import sqlalchemy as sa
revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('transactions', sa.Column('subcategory', sa.String, nullable=False, server_default=''))
    op.add_column('transactions', sa.Column('payment', sa.String, nullable=False, server_default='Outros'))

def downgrade():
    with op.batch_alter_table('transactions') as batch:
        batch.drop_column('subcategory')
        batch.drop_column('payment')
