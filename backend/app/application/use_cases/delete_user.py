from __future__ import annotations

from app.domain.exceptions import NotFoundError, PermissionDeniedError
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.role import Role


class DeleteUser:
    """Owner removes a user entirely; their account and data are gone for good.

    The user's existing JWT keeps its signature but no longer resolves to a
    row, so their next request is rejected and the Mini App sends them back
    through sign-in, where a fresh, empty client-role account is created for
    their Telegram id — exactly as if they were opening the app for the
    first time.
    """

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def execute(self, actor_role: Role, target_user_id: int) -> None:
        if actor_role != Role.OWNER:
            raise PermissionDeniedError("Only the owner can delete users")

        target = self._users.get_by_id(target_user_id)
        if target is None:
            raise NotFoundError(f"User {target_user_id} not found")
        if target.role == Role.OWNER:
            raise PermissionDeniedError("Cannot delete another owner")

        self._users.delete(target_user_id)
