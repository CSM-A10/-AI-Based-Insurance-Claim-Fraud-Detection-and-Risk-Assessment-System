"""Persist optional per-user request keys for safe explicit retries."""
from alembic import op
import sqlalchemy as sa
revision='002'
down_revision='001'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('idempotency_keys',
        sa.Column('user_id',sa.String(36),sa.ForeignKey('users.id'),primary_key=True),
        sa.Column('operation',sa.String(30),primary_key=True),
        sa.Column('key',sa.String(128),primary_key=True),
        sa.Column('request_hash',sa.String(64),nullable=False),
        sa.Column('resource_id',sa.String(36),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))

def downgrade():
    op.drop_table('idempotency_keys')
