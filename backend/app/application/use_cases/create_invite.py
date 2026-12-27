from __future__ import annotations

import secrets

from app.domain.entities.invite import Invite, InviteStatus
from app.domain.repositories.invite_repository import InviteRepository


class CreateInvite:
    """Admin generates a one-time invite link token for a prospective client."""

    def __init__(self, invite_repository: InviteRepository) -> None:
        self._invites = invite_repository

    def execute(self, admin_id: int) -> Invite:
        invite = Invite(
            id=None,
            token=secrets.token_urlsafe(16),
            admin_id=admin_id,
            status=InviteStatus.PENDING,
        )
        return self._invites.save(invite)
