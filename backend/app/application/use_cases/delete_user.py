from __future__ import annotations

from app.domain.entities.user import User
from app.domain.exceptions import NotFoundError, PermissionDeniedError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.client_access_policy import ClientAccessPolicy
from app.domain.value_objects.role import Role


class DeleteUser:
    """Removes a user entirely; their account and data are gone for good.

    The owner can delete anyone except another owner. An admin or superadmin
    may also delete their own clients — the same "own clients" scope
    ClientAccessPolicy already grants them for balance/fee/etc.

    The user's existing JWT keeps its signature but no longer resolves to a
    row, so their next request is rejected and the Mini App sends them back
    through sign-in, where a fresh, empty client-role account is created for
    their Telegram id — exactly as if they were opening the app for the
    first time.
    """

    def __init__(self, user_repository: UserRepository, client_repository: ClientRepository) -> None:
        self._users = user_repository
        self._clients = client_repository

    def execute(self, actor: User, target_user_id: int) -> None:
        target = self._users.get_by_id(target_user_id)
        if target is None:
            raise NotFoundError(f"User {target_user_id} not found")

        if actor.role == Role.OWNER:
            if target.role == Role.OWNER:
                raise PermissionDeniedError("Cannot delete another owner")
            self._users.delete(target_user_id)
            return

        if target.role == Role.CLIENT:
            client = self._clients.get_by_user_id(target_user_id)
            client_admin = self._users.get_by_id(client.admin_id) if client is not None else None
            if client is not None and ClientAccessPolicy.can_manage(actor, client, client_admin):
                self._users.delete(target_user_id)
                return

        raise PermissionDeniedError("You do not have permission to delete this user")
