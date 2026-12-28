from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class TelegramProfile:
    telegram_id: int
    display_name: str
    username: str | None = None


class AuthenticateTelegramUser:
    """Finds the user for a verified Telegram identity, creating a client-role shell on first contact."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def execute(self, profile: TelegramProfile) -> User:
        existing = self._users.get_by_telegram_id(profile.telegram_id)
        if existing is not None:
            if existing.username != profile.username:
                existing.username = profile.username
                existing = self._users.save(existing)
            return existing

        return self._users.save(
            User(
                id=None,
                telegram_id=profile.telegram_id,
                role=Role.CLIENT,
                display_name=profile.display_name,
                email=None,
                phone=None,
                username=profile.username,
            )
        )
