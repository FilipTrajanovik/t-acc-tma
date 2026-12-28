"""store the Telegram username so clients can message their admin directly

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-29

"""
from alembic import op
import sqlalchemy as sa

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("username", sa.String(length=32), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "username")
