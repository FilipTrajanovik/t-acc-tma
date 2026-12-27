from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities.client import Client
from app.domain.value_objects.money import Money


@dataclass(frozen=True)
class WithdrawalDecision:
    allowed: bool
    reason: str | None = None
    message: str | None = None


class WithdrawalPolicy:
    """Decides whether a client may withdraw, independent of persistence or transport."""

    @staticmethod
    def evaluate(client: Client, amount: Money) -> WithdrawalDecision:
        if not client.fee_paid:
            return WithdrawalDecision(
                allowed=False,
                reason="fee_not_settled",
                message="Withdrawal cannot happen until your account fee is settled. Please contact your admin.",
            )
        if amount.cents <= 0:
            return WithdrawalDecision(
                allowed=False,
                reason="invalid_amount",
                message="Withdrawal amount must be greater than zero.",
            )
        if amount.cents > client.balance.cents:
            return WithdrawalDecision(
                allowed=False,
                reason="insufficient_balance",
                message="Withdrawal amount exceeds available balance.",
            )
        return WithdrawalDecision(allowed=True)
