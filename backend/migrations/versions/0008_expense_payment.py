from alembic import op
import sqlalchemy as sa
import json

revision = '0008'
down_revision = '0007'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('transactions') as batch:
        batch.alter_column('payment', existing_type=sa.String(), nullable=True, server_default=None)
    op.execute("UPDATE transactions SET payment = NULL WHERE kind != 'despesa'")
    conn = op.get_bind()
    for row in conn.execute(sa.text('SELECT id, config FROM recurrences')).mappings().all():
        config = json.loads(row['config'])
        if config.get('kind') != 'despesa':
            config.update(payment=None, card_id=None, installments=1, first_installment=1, first_invoice=None)
            conn.execute(sa.text('UPDATE recurrences SET config=:config WHERE id=:id'), {'config':json.dumps(config), 'id':row['id']})


def downgrade():
    op.execute("UPDATE transactions SET payment = 'Outros' WHERE payment IS NULL")
    with op.batch_alter_table('transactions') as batch:
        batch.alter_column('payment', existing_type=sa.String(), nullable=False, server_default='Outros')
