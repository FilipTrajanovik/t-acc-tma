from __future__ import annotations

from app.domain.entities.deposit_address import DepositAddress
from app.domain.repositories.deposit_address_repository import DepositAddressRepository
from app.domain.value_objects.crypto_currency import CryptoCurrency


class ManageDepositAddresses:
    """Admin sets a crypto deposit address per client/currency; client reads their own."""

    def __init__(self, deposit_addresses: DepositAddressRepository) -> None:
        self._deposit_addresses = deposit_addresses

    def set_address(self, client_id: int, currency: CryptoCurrency, address: str) -> DepositAddress:
        existing = self._deposit_addresses.get_by_client_and_currency(client_id, currency)
        if existing is not None:
            existing.address = address
            return self._deposit_addresses.save(existing)
        return self._deposit_addresses.save(
            DepositAddress(id=None, client_id=client_id, currency=currency, address=address)
        )

    def remove_address(self, client_id: int, currency: CryptoCurrency) -> None:
        existing = self._deposit_addresses.get_by_client_and_currency(client_id, currency)
        if existing is not None and existing.id is not None:
            self._deposit_addresses.delete(existing.id)

    def list_for_client(self, client_id: int) -> list[DepositAddress]:
        return self._deposit_addresses.list_by_client(client_id)
