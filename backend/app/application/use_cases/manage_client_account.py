from __future__ import annotations

from app.domain.entities.client import Client
from app.domain.exceptions import NotFoundError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.value_objects.money import Money


class ManageClientAccount:
    """Admin-side operations on a single client's balance and fee."""

    def __init__(self, client_repository: ClientRepository) -> None:
        self._clients = client_repository

    def set_balance(self, client_id: int, new_balance: Money) -> Client:
        client = self._get(client_id)
        client.balance = new_balance
        return self._clients.save(client)

    def set_fee(self, client_id: int, fee: Money, paid: bool) -> Client:
        client = self._get(client_id)
        client.set_fee(fee, paid)
        return self._clients.save(client)

    def reassign_admin(self, client_id: int, new_admin_id: int) -> Client:
        client = self._get(client_id)
        client.admin_id = new_admin_id
        return self._clients.save(client)

    def _get(self, client_id: int) -> Client:
        client = self._clients.get_by_id(client_id)
        if client is None:
            raise NotFoundError(f"Client {client_id} not found")
        return client
