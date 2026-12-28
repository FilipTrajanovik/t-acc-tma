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
    username: str | None = None
    superadmin_id: int | None = None
    created_at: datetime | None = None
    default_balance_cents: int = 0
    default_fee_cents: int = 0
    default_currency: str = "EUR"
    default_btc_address: str | None = None
    default_eth_address: str | None = None
    default_xrp_address: str | None = None
    default_usdt_address: str | None = None
