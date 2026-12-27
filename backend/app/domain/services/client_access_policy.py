from __future__ import annotations

from app.domain.entities.client import Client
from app.domain.entities.user import User
from app.domain.value_objects.role import Role


class ClientAccessPolicy:
    """Who may view or manage a given client's account.

    Admins act only on their own clients; a superadmin acts only on clients
    whose admin reports to them; the owner acts on everyone.
    """

    @staticmethod
    def can_manage(actor: User, client: Client, client_admin: User | None) -> bool:
        if actor.role == Role.OWNER:
            return True
        if actor.role == Role.ADMIN:
            return client.admin_id == actor.id
        if actor.role == Role.SUPERADMIN:
            return client_admin is not None and client_admin.superadmin_id == actor.id
        return False
