from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class AdminInviteStatus(str, Enum):
    PENDING = "pending"
    USED = "used"


@dataclass
class AdminInvite:
    """A one-time link an owner hands someone they want to make an admin.

    Unlike a client Invite, claiming it promotes the claimer's own account
    straight to ADMIN — there's no balance/phone-confirmation step.
    """

    id: int | None
    token: str
    owner_id: int
    status: AdminInviteStatus
    used_by_user_id: int | None = None
    created_at: datetime | None = None
    used_at: datetime | None = None

    def claim(self, user_id: int, used_at: datetime) -> None:
        if self.status is not AdminInviteStatus.PENDING:
            raise ValueError("This admin invite link is invalid or has already been used.")
        self.status = AdminInviteStatus.USED
        self.used_by_user_id = user_id
        self.used_at = used_at
