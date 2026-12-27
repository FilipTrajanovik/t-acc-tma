from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.domain.value_objects.crypto_currency import CryptoCurrency


@dataclass
class DepositAddress:
    id: int | None
    client_id: int
    currency: CryptoCurrency
    address: str
    created_at: datetime | None = None
