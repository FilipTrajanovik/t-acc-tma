from __future__ import annotations

from datetime import datetime, timezone

from app.domain.entities.admin_invite import AdminInvite
from app.domain.exceptions import InvalidInviteError, NotFoundError
from app.domain.repositories.admin_invite_repository import AdminInviteRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.role import Role


class ClaimAdminInvite:
    """Promotes the claiming user to ADMIN. Authorization comes from holding a
    valid, unused token the owner generated — not from the claimer's own
    (lesser) role, so this bypasses RoleAssignmentPolicy by design."""

    def __init__(self, admin_invite_repository: AdminInviteRepository, user_repository: UserRepository) -> None:
        self._invites = admin_invite_repository
        self._users = user_repository

    def execute(self, invite_token: str, user_id: int) -> AdminInvite:
        invite = self._invites.get_by_token(invite_token)
        if invite is None:
            raise InvalidInviteError("This admin invite link is invalid or has already been used.")

        user = self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")

        invite.claim(user_id, datetime.now(timezone.utc))
        saved_invite = self._invites.save(invite)

        if user.role != Role.OWNER:
            user.role = Role.ADMIN
            self._users.save(user)

        return saved_invite
