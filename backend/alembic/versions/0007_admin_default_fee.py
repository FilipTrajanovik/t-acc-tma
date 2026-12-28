"""let admins set a default per-client fee alongside the default balance

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-29

"""
from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("default_fee_cents", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("users", "default_fee_cents")
