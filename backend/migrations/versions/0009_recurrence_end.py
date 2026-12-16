from alembic import op
import sqlalchemy as sa

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('recurrences', sa.Column('ended_on', sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table('recurrences') as batch:
        batch.drop_column('ended_on')
