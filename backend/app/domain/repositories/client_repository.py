from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.client import Client


class ClientRepository(ABC):
    @abstractmethod
    def get_by_id(self, client_id: int) -> Client | None: ...

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> Client | None: ...

    @abstractmethod
    def list_by_admin(self, admin_id: int) -> list[Client]: ...

    @abstractmethod
    def list_all(self) -> list[Client]: ...

    @abstractmethod
    def save(self, client: Client) -> Client: ...
