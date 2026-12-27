from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.domain.value_objects.money import Money


@dataclass
class Client:
    id: int | None
    user_id: int
    admin_id: int
    balance: Money
    fee: Money
    fee_paid: bool
    created_at: datetime | None = None

    def credit(self, amount: Money) -> None:
        self.balance = self.balance + amount

    def debit(self, amount: Money) -> None:
        self.balance = self.balance - amount

    def set_fee(self, fee: Money, paid: bool) -> None:
        self.fee = fee
        self.fee_paid = paid
