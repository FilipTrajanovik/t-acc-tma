from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class InviteStatus(str, Enum):
    PENDING = "pending"
    CLAIMED = "claimed"
    USED = "used"


@dataclass
class Invite:
    """One row per prospective client's progress through a reusable invite link.

    The same admin-generated token can be claimed by any number of different
    telegram users — each gets their own Invite row, looked up by
    (token, telegram_id), so claims never collide or expire the link for
    anyone else. PENDING -> CLAIMED happens when the invitee opens the Mini
    App and enters their email (we now know their telegram_id). CLAIMED ->
    USED only happens once the Telegram bot webhook confirms they actually
    shared their phone number as a contact message — the phone cannot come
    from the Mini App's JavaScript, only from the bot.
    """

    id: int | None
    token: str
    admin_id: int
    status: InviteStatus
    telegram_id: int | None = None
    display_name: str | None = None
    email: str | None = None
    created_at: datetime | None = None
    used_at: datetime | None = None

    def claim(self, telegram_id: int, display_name: str, email: str) -> None:
        if self.status is InviteStatus.USED:
            raise ValueError("You've already completed onboarding with this invite")
        self.status = InviteStatus.CLAIMED
        self.telegram_id = telegram_id
        self.display_name = display_name
        self.email = email

    def mark_used(self, used_at: datetime) -> None:
        if self.status is not InviteStatus.CLAIMED:
            raise ValueError("Invite must be claimed before it can be used")
        self.status = InviteStatus.USED
        self.used_at = used_at
