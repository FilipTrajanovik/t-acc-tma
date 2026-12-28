"""widen money columns from int to bigint: int overflowed on large balances

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-28

"""
from alembic import op
import sqlalchemy as sa

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("users", "default_balance_cents", type_=sa.BigInteger())
    op.alter_column("users", "default_fee_cents", type_=sa.BigInteger())
    op.alter_column("clients", "balance_cents", type_=sa.BigInteger())
    op.alter_column("clients", "fee_cents", type_=sa.BigInteger())
    op.alter_column("withdrawals", "amount_cents", type_=sa.BigInteger())


def downgrade() -> None:
    op.alter_column("users", "default_balance_cents", type_=sa.Integer())
    op.alter_column("users", "default_fee_cents", type_=sa.Integer())
    op.alter_column("clients", "balance_cents", type_=sa.Integer())
    op.alter_column("clients", "fee_cents", type_=sa.Integer())
    op.alter_column("withdrawals", "amount_cents", type_=sa.Integer())
