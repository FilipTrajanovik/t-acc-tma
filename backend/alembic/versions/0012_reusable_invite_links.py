"""drop the unique constraint on invites.token: one link, many claimants

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-29

"""
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_index("ix_invites_token", table_name="invites")
    op.create_index("ix_invites_token", "invites", ["token"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_invites_token", table_name="invites")
    op.create_index("ix_invites_token", "invites", ["token"], unique=True)
