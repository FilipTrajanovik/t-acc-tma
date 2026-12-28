from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from app.domain.value_objects.money import Money


class WithdrawalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"


@dataclass
class Withdrawal:
    id: int | None
    client_id: int
    amount: Money
    status: WithdrawalStatus
    requested_at: datetime | None = None
    decided_at: datetime | None = None
    decided_by: int | None = None

    def approve(self, decided_by: int, decided_at: datetime) -> None:
        self.status = WithdrawalStatus.APPROVED
        self.decided_by = decided_by
        self.decided_at = decided_at

    def reject(self, decided_by: int, decided_at: datetime) -> None:
        self.status = WithdrawalStatus.REJECTED
        self.decided_by = decided_by
        self.decided_at = decided_at
