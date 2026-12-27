from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.deposit_address import DepositAddress
from app.domain.value_objects.crypto_currency import CryptoCurrency


class DepositAddressRepository(ABC):
    @abstractmethod
    def list_by_client(self, client_id: int) -> list[DepositAddress]: ...

    @abstractmethod
    def get_by_client_and_currency(self, client_id: int, currency: CryptoCurrency) -> DepositAddress | None: ...

    @abstractmethod
    def save(self, deposit_address: DepositAddress) -> DepositAddress: ...

    @abstractmethod
    def delete(self, deposit_address_id: int) -> None: ...
