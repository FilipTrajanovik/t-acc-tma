from __future__ import annotations

from datetime import datetime, timezone

from app.application.dto import WithdrawalSummary
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.withdrawal_repository import WithdrawalRepository


class ListWithdrawals:
    """Lists withdrawal requests visible to the requester: an admin's own clients, or everyone for owner/superadmin."""

    def __init__(
        self,
        withdrawal_repository: WithdrawalRepository,
        client_repository: ClientRepository,
        user_repository: UserRepository,
    ) -> None:
        self._withdrawals = withdrawal_repository
        self._clients = client_repository
        self._users = user_repository

    def for_admin(self, admin_id: int) -> list[WithdrawalSummary]:
        client_ids = [client.id for client in self._clients.list_by_admin(admin_id)]
        return self._summaries(client_ids)

    def for_superadmin(self, superadmin_id: int) -> list[WithdrawalSummary]:
        admin_ids = [user.id for user in self._users.list_all() if user.superadmin_id == superadmin_id]
        client_ids = [client.id for admin_id in admin_ids for client in self._clients.list_by_admin(admin_id)]
        return self._summaries(client_ids)

    def all_withdrawals(self) -> list[WithdrawalSummary]:
        client_ids = [client.id for client in self._clients.list_all()]
        return self._summaries(client_ids)

    def _summaries(self, client_ids: list[int]) -> list[WithdrawalSummary]:
        withdrawals = self._withdrawals.list_by_client_ids(client_ids)
        summaries = []
        for withdrawal in withdrawals:
            client = self._clients.get_by_id(withdrawal.client_id)
            user = self._users.get_by_id(client.user_id) if client else None
            display_name = user.display_name if user else f"Client #{withdrawal.client_id}"
            summaries.append(
                WithdrawalSummary(
                    id=withdrawal.id,
                    client_id=withdrawal.client_id,
                    client_display_name=display_name,
                    amount_cents=withdrawal.amount.cents,
                    currency=withdrawal.amount.currency,
                    status=withdrawal.status.value,
                    requested_at=withdrawal.requested_at,
                    decided_at=withdrawal.decided_at,
                    decided_by=withdrawal.decided_by,
                )
            )
        summaries.sort(key=lambda s: s.requested_at or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
        return summaries
