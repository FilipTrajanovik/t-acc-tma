from __future__ import annotations

import secrets

from app.domain.entities.admin_invite import AdminInvite, AdminInviteStatus
from app.domain.repositories.admin_invite_repository import AdminInviteRepository


class CreateAdminInvite:
    """Owner generates a one-time invite link that promotes whoever opens it to ADMIN."""

    def __init__(self, admin_invite_repository: AdminInviteRepository) -> None:
        self._invites = admin_invite_repository

    def execute(self, owner_id: int) -> AdminInvite:
        invite = AdminInvite(
            id=None,
            token=secrets.token_urlsafe(16),
            owner_id=owner_id,
            status=AdminInviteStatus.PENDING,
        )
        return self._invites.save(invite)
