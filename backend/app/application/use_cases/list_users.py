from __future__ import annotations

from dataclasses import dataclass

from app.application.dto import UserSummary
from app.domain.repositories.user_repository import UserRepository


@dataclass
class ListUsers:
    users: UserRepository

    def all_users(self) -> list[UserSummary]:
        return [
            UserSummary(
                id=user.id,
                telegram_id=user.telegram_id,
                role=user.role,
                display_name=user.display_name,
                email=user.email,
                phone=user.phone,
            )
            for user in self.users.list_all()
        ]
