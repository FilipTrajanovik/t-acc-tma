from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt

from app.application.dto import AuthenticatedUser
from app.domain.value_objects.role import Role


class JwtSessionIssuer:
    """Issues and verifies short-lived session tokens carrying user id and role."""

    def __init__(self, secret: str, algorithm: str, expires_minutes: int) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expires_minutes = expires_minutes

    def issue(self, user: AuthenticatedUser) -> str:
        payload = {
            "sub": str(user.id),
            "telegram_id": user.telegram_id,
            "role": user.role.value,
            "display_name": user.display_name,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=self._expires_minutes),
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def verify(self, token: str) -> AuthenticatedUser:
        payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        return AuthenticatedUser(
            id=int(payload["sub"]),
            telegram_id=payload["telegram_id"],
            role=Role(payload["role"]),
            display_name=payload["display_name"],
        )
