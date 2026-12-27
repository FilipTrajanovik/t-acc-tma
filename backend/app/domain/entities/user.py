from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.domain.value_objects.role import Role


@dataclass
class User:
    id: int | None
    telegram_id: int
    role: Role
    display_name: str
    email: str | None
    phone: str | None
    superadmin_id: int | None = None
    created_at: datetime | None = None
