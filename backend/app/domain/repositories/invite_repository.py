from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.invite import Invite


class InviteRepository(ABC):
    @abstractmethod
    def get_by_token(self, token: str) -> Invite | None: ...

    @abstractmethod
    def save(self, invite: Invite) -> Invite: ...
