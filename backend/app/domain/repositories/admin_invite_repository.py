from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.admin_invite import AdminInvite


class AdminInviteRepository(ABC):
    @abstractmethod
    def get_by_token(self, token: str) -> AdminInvite | None: ...

    @abstractmethod
    def list_by_owner(self, owner_id: int) -> list[AdminInvite]: ...

    @abstractmethod
    def save(self, invite: AdminInvite) -> AdminInvite: ...
