from __future__ import annotations

from datetime import datetime, timezone

from app.application.dto import WithdrawalResult
from app.domain.entities.withdrawal import Withdrawal, WithdrawalStatus
from app.domain.exceptions import NotFoundError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.withdrawal_repository import WithdrawalRepository
from app.domain.services.withdrawal_policy import WithdrawalPolicy
from app.domain.value_objects.money import Money


class RequestWithdrawal:
    """A client asks to withdraw funds; blocked while their fee is unpaid."""

    def __init__(
        self,
        client_repository: ClientRepository,
        withdrawal_repository: WithdrawalRepository,
    ) -> None:
        self._clients = client_repository
        self._withdrawals = withdrawal_repository

    def execute(self, client_id: int, amount: Money) -> WithdrawalResult:
        client = self._clients.get_by_id(client_id)
        if client is None:
            raise NotFoundError(f"Client {client_id} not found")

        decision = WithdrawalPolicy.evaluate(client, amount)
        if not decision.allowed:
            return WithdrawalResult(allowed=False, reason=decision.reason, message=decision.message)

        withdrawal = self._withdrawals.save(
            Withdrawal(
                id=None,
                client_id=client_id,
                amount=amount,
                status=WithdrawalStatus.PENDING,
                requested_at=datetime.now(timezone.utc),
            )
        )
        return WithdrawalResult(allowed=True, reason=None, message=None, withdrawal_id=withdrawal.id)
