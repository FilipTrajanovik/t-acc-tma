from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.withdrawal import Withdrawal


class WithdrawalRepository(ABC):
    @abstractmethod
    def list_by_client(self, client_id: int) -> list[Withdrawal]: ...

    @abstractmethod
    def save(self, withdrawal: Withdrawal) -> Withdrawal: ...
