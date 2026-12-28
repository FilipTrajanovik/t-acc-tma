"""add per-admin default balance and deposit addresses for new clients

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-28

"""
from alembic import op
import sqlalchemy as sa

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("default_balance_cents", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("default_currency", sa.String(length=3), nullable=False, server_default="EUR"))
    op.add_column("users", sa.Column("default_btc_address", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("default_eth_address", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("default_xrp_address", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("default_usdt_address", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "default_usdt_address")
    op.drop_column("users", "default_xrp_address")
    op.drop_column("users", "default_eth_address")
    op.drop_column("users", "default_btc_address")
    op.drop_column("users", "default_currency")
    op.drop_column("users", "default_balance_cents")
