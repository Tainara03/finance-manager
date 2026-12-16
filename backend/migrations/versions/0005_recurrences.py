from alembic import op
import sqlalchemy as sa
revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('recurrences', sa.Column('id', sa.String, primary_key=True), sa.Column('config', sa.JSON, nullable=False), sa.Column('generated', sa.Integer, nullable=False), sa.Column('active', sa.Boolean, nullable=False))

def downgrade():
    op.drop_table('recurrences')
