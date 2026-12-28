"""app currency is USD, not EUR: backfill existing rows and change server defaults

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-29

"""
from alembic import op
import sqlalchemy as sa

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE users SET default_currency = 'USD' WHERE default_currency = 'EUR'")
    op.execute("UPDATE clients SET currency = 'USD' WHERE currency = 'EUR'")
    op.execute("UPDATE withdrawals SET currency = 'USD' WHERE currency = 'EUR'")

    op.alter_column("users", "default_currency", server_default="USD")
    op.alter_column("clients", "currency", server_default="USD")
    op.alter_column("withdrawals", "currency", server_default="USD")


def downgrade() -> None:
    op.alter_column("users", "default_currency", server_default="EUR")
    op.alter_column("clients", "currency", server_default="EUR")
    op.alter_column("withdrawals", "currency", server_default="EUR")
