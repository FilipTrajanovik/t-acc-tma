from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class AdminInviteStatus(str, Enum):
    PENDING = "pending"
    USED = "used"


@dataclass
class AdminInvite:
    """A reusable link an owner hands out to promote people to admin.

    Unlike a client Invite, claiming it promotes the claimer's own account
    straight to ADMIN — there's no balance/phone-confirmation step. The link
    never expires and is not consumed by a claim: any number of people can
    open it and each is promoted. used_by_user_id/used_at just reflect the
    most recent claim, for the owner's visibility.
    """

    id: int | None
    token: str
    owner_id: int
    status: AdminInviteStatus
    used_by_user_id: int | None = None
    created_at: datetime | None = None
    used_at: datetime | None = None

    def claim(self, user_id: int, used_at: datetime) -> None:
        self.used_by_user_id = user_id
        self.used_at = used_at
