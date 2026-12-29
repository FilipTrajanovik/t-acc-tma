from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.invite import Invite, InviteStatus


class InviteRepository(ABC):
    @abstractmethod
    def get_by_token(self, token: str) -> Invite | None: ...

    @abstractmethod
    def get_by_telegram_id_and_status(self, telegram_id: int, status: InviteStatus) -> Invite | None: ...

    @abstractmethod
    def get_claim(self, token: str, telegram_id: int) -> Invite | None:
        """This specific telegram user's own row for this link, if they've opened it before."""
        ...

    @abstractmethod
    def list_by_admin(self, admin_id: int) -> list[Invite]: ...

    @abstractmethod
    def save(self, invite: Invite) -> Invite: ...
