"""invite claim fields for phone-confirmation gated onboarding

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-27

"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("invites", sa.Column("telegram_id", sa.BigInteger(), nullable=True))
    op.add_column("invites", sa.Column("display_name", sa.String(255), nullable=True))
    op.add_column("invites", sa.Column("email", sa.String(255), nullable=True))
    op.create_index("ix_invites_telegram_id", "invites", ["telegram_id"])


def downgrade() -> None:
    op.drop_index("ix_invites_telegram_id", table_name="invites")
    op.drop_column("invites", "email")
    op.drop_column("invites", "display_name")
    op.drop_column("invites", "telegram_id")
