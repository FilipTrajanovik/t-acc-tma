from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities.user import User
from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository


@dataclass
class UpdateProfile:
    users: UserRepository

    def execute(self, user_id: int, display_name: str, email: str | None, phone: str | None) -> User:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User not found")
        user.display_name = display_name
        user.email = email
        user.phone = phone
        return self.users.save(user)
