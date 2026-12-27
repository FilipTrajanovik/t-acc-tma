from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class InviteStatus(str, Enum):
    PENDING = "pending"
    USED = "used"


@dataclass
class Invite:
    id: int | None
    token: str
    admin_id: int
    status: InviteStatus
    created_at: datetime | None = None
    used_at: datetime | None = None

    def mark_used(self, used_at: datetime) -> None:
        if self.status is InviteStatus.USED:
            raise ValueError("Invite already used")
        self.status = InviteStatus.USED
        self.used_at = used_at
