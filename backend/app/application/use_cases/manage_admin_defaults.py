from __future__ import annotations

from dataclasses import dataclass

from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.money import Money


@dataclass(frozen=True)
class AdminDefaults:
    balance: Money
    fee: Money
    btc_address: str | None
    eth_address: str | None
    xrp_address: str | None
    usdt_address: str | None


class ManageAdminDefaults:
    """What a new client of this admin starts with: an opening balance and,
    optionally, deposit addresses that are the same for every one of their
    clients (e.g. the admin's own shared wallets)."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def get(self, admin_id: int) -> AdminDefaults:
        admin = self._get(admin_id)
        return AdminDefaults(
            balance=Money(admin.default_balance_cents, admin.default_currency),
            fee=Money(admin.default_fee_cents, admin.default_currency),
            btc_address=admin.default_btc_address,
            eth_address=admin.default_eth_address,
            xrp_address=admin.default_xrp_address,
            usdt_address=admin.default_usdt_address,
        )

    def set(self, admin_id: int, defaults: AdminDefaults) -> AdminDefaults:
        admin = self._get(admin_id)
        admin.default_balance_cents = defaults.balance.cents
        admin.default_currency = defaults.balance.currency
        admin.default_fee_cents = defaults.fee.cents
        admin.default_btc_address = defaults.btc_address
        admin.default_eth_address = defaults.eth_address
        admin.default_xrp_address = defaults.xrp_address
        admin.default_usdt_address = defaults.usdt_address
        self._users.save(admin)
        return self.get(admin_id)

    def _get(self, admin_id: int):
        admin = self._users.get_by_id(admin_id)
        if admin is None:
            raise NotFoundError(f"User {admin_id} not found")
        return admin
