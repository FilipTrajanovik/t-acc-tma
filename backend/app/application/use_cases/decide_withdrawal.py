from __future__ import annotations

from datetime import datetime, timezone

from app.domain.entities.withdrawal import Withdrawal, WithdrawalStatus
from app.domain.exceptions import ConflictError, NotFoundError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.withdrawal_repository import WithdrawalRepository


class DecideWithdrawal:
    """Admin approves or rejects a pending withdrawal; approving debits the client's balance."""

    def __init__(self, withdrawal_repository: WithdrawalRepository, client_repository: ClientRepository) -> None:
        self._withdrawals = withdrawal_repository
        self._clients = client_repository

    def approve(self, withdrawal_id: int, decided_by: int) -> Withdrawal:
        withdrawal = self._get_pending(withdrawal_id)
        client = self._clients.get_by_id(withdrawal.client_id)
        if client is None:
            raise NotFoundError(f"Client {withdrawal.client_id} not found")
        if withdrawal.amount.cents > client.balance.cents:
            raise ConflictError("Withdrawal exceeds the client's current balance")
        client.balance = client.balance - withdrawal.amount
        self._clients.save(client)
        withdrawal.approve(decided_by, datetime.now(timezone.utc))
        return self._withdrawals.save(withdrawal)

    def reject(self, withdrawal_id: int, decided_by: int) -> Withdrawal:
        withdrawal = self._get_pending(withdrawal_id)
        withdrawal.reject(decided_by, datetime.now(timezone.utc))
        return self._withdrawals.save(withdrawal)

    def _get_pending(self, withdrawal_id: int) -> Withdrawal:
        withdrawal = self._withdrawals.get_by_id(withdrawal_id)
        if withdrawal is None:
            raise NotFoundError(f"Withdrawal {withdrawal_id} not found")
        if withdrawal.status != WithdrawalStatus.PENDING:
            raise ConflictError("This withdrawal has already been decided")
        return withdrawal
