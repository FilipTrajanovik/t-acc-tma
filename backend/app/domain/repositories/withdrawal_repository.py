from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.withdrawal import Withdrawal


class WithdrawalRepository(ABC):
    @abstractmethod
    def get_by_id(self, withdrawal_id: int) -> Withdrawal | None: ...

    @abstractmethod
    def list_by_client(self, client_id: int) -> list[Withdrawal]: ...

    @abstractmethod
    def list_by_client_ids(self, client_ids: list[int]) -> list[Withdrawal]: ...

    @abstractmethod
    def save(self, withdrawal: Withdrawal) -> Withdrawal: ...
