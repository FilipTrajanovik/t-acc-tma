from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    telegram_id: int
    role: Role
    display_name: str


@dataclass(frozen=True)
class ClientSummary:
    id: int
    display_name: str
    balance_cents: int
    currency: str
    fee_cents: int
    fee_paid: bool
    admin_id: int | None = None
    admin_display_name: str | None = None


@dataclass(frozen=True)
class UserSummary:
    id: int
    telegram_id: int
    role: Role
    display_name: str
    email: str | None
    phone: str | None


@dataclass(frozen=True)
class WithdrawalResult:
    allowed: bool
    reason: str | None
    message: str | None
    withdrawal_id: int | None = None


@dataclass(frozen=True)
class WithdrawalSummary:
    id: int
    client_id: int
    client_display_name: str
    amount_cents: int
    currency: str
    status: str
    requested_at: datetime | None
    decided_at: datetime | None
    decided_by: int | None
