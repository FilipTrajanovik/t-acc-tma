from __future__ import annotations

from app.application.dto import ClientSummary
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.user_repository import UserRepository


class ListClients:
    """Lists clients visible to the requester: an admin's own, or everyone for owner/superadmin."""

    def __init__(self, client_repository: ClientRepository, user_repository: UserRepository) -> None:
        self._clients = client_repository
        self._users = user_repository

    def for_admin(self, admin_id: int) -> list[ClientSummary]:
        return [self._to_summary(client) for client in self._clients.list_by_admin(admin_id)]

    def for_superadmin(self, superadmin_id: int) -> list[ClientSummary]:
        admin_ids = [user.id for user in self._users.list_all() if user.superadmin_id == superadmin_id]
        clients = [client for admin_id in admin_ids for client in self._clients.list_by_admin(admin_id)]
        return [self._to_summary(client) for client in clients]

    def all_clients(self) -> list[ClientSummary]:
        return [self._to_summary(client) for client in self._clients.list_all()]

    def _to_summary(self, client) -> ClientSummary:
        user = self._users.get_by_id(client.user_id)
        display_name = user.display_name if user else f"Client #{client.id}"
        admin = self._users.get_by_id(client.admin_id)
        return ClientSummary(
            id=client.id,
            display_name=display_name,
            balance_cents=client.balance.cents,
            currency=client.balance.currency,
            fee_cents=client.fee.cents,
            fee_paid=client.fee_paid,
            admin_id=client.admin_id,
            admin_display_name=admin.display_name if admin else None,
        )
