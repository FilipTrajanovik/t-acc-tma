from __future__ import annotations

from app.domain.entities.client import Client
from app.domain.entities.deposit_address import DepositAddress
from app.domain.entities.document import Document
from app.domain.entities.admin_invite import AdminInvite
from app.domain.entities.invite import Invite
from app.domain.entities.product import Product
from app.domain.entities.user import User
from app.domain.entities.withdrawal import Withdrawal
from app.domain.repositories.admin_invite_repository import AdminInviteRepository
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.deposit_address_repository import DepositAddressRepository
from app.domain.repositories.document_repository import DocumentRepository
from app.domain.repositories.document_storage_port import DocumentStoragePort
from app.domain.repositories.invite_repository import InviteRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.withdrawal_repository import WithdrawalRepository
from app.domain.value_objects.crypto_currency import CryptoCurrency


class InMemoryUserRepository(UserRepository):
    def __init__(self) -> None:
        self._rows: dict[int, User] = {}
        self._next_id = 1

    def get_by_id(self, user_id: int) -> User | None:
        return self._rows.get(user_id)

    def get_by_telegram_id(self, telegram_id: int) -> User | None:
        return next((user for user in self._rows.values() if user.telegram_id == telegram_id), None)

    def list_by_role(self, role: str) -> list[User]:
        return [user for user in self._rows.values() if user.role.value == role]

    def list_all(self) -> list[User]:
        return list(self._rows.values())

    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        self._rows[user.id] = user
        return user

    def delete(self, user_id: int) -> None:
        self._rows.pop(user_id, None)


class InMemoryClientRepository(ClientRepository):
    def __init__(self) -> None:
        self._rows: dict[int, Client] = {}
        self._next_id = 1

    def get_by_id(self, client_id: int) -> Client | None:
        return self._rows.get(client_id)

    def get_by_user_id(self, user_id: int) -> Client | None:
        return next((client for client in self._rows.values() if client.user_id == user_id), None)

    def list_by_admin(self, admin_id: int) -> list[Client]:
        return [client for client in self._rows.values() if client.admin_id == admin_id]

    def list_all(self) -> list[Client]:
        return list(self._rows.values())

    def save(self, client: Client) -> Client:
        if client.id is None:
            client.id = self._next_id
            self._next_id += 1
        self._rows[client.id] = client
        return client


class InMemoryInviteRepository(InviteRepository):
    """A list, not a dict keyed by token: the same token is shared by every
    claimant's own row, so it can't be a unique key here either."""

    def __init__(self) -> None:
        self._rows: list[Invite] = []
        self._next_id = 1

    def get_by_token(self, token: str) -> Invite | None:
        matches = [invite for invite in self._rows if invite.token == token]
        return min(matches, key=lambda invite: invite.id) if matches else None

    def get_claim(self, token: str, telegram_id: int) -> Invite | None:
        return next(
            (invite for invite in self._rows if invite.token == token and invite.telegram_id == telegram_id), None
        )

    def get_by_telegram_id_and_status(self, telegram_id: int, status) -> Invite | None:
        return next(
            (invite for invite in self._rows if invite.telegram_id == telegram_id and invite.status == status),
            None,
        )

    def list_by_admin(self, admin_id: int) -> list[Invite]:
        return [invite for invite in self._rows if invite.admin_id == admin_id]

    def save(self, invite: Invite) -> Invite:
        if invite.id is None:
            invite.id = self._next_id
            self._next_id += 1
            self._rows.append(invite)
        return invite


class InMemoryWithdrawalRepository(WithdrawalRepository):
    def __init__(self) -> None:
        self._rows: list[Withdrawal] = []
        self._next_id = 1

    def get_by_id(self, withdrawal_id: int) -> Withdrawal | None:
        return next((w for w in self._rows if w.id == withdrawal_id), None)

    def list_by_client(self, client_id: int) -> list[Withdrawal]:
        return [withdrawal for withdrawal in self._rows if withdrawal.client_id == client_id]

    def list_by_client_ids(self, client_ids: list[int]) -> list[Withdrawal]:
        return [withdrawal for withdrawal in self._rows if withdrawal.client_id in client_ids]

    def save(self, withdrawal: Withdrawal) -> Withdrawal:
        if withdrawal.id is None:
            withdrawal.id = self._next_id
            self._next_id += 1
            self._rows.append(withdrawal)
        return withdrawal


class InMemoryDocumentRepository(DocumentRepository):
    def __init__(self) -> None:
        self._rows: list[Document] = []
        self._next_id = 1

    def list_by_client(self, client_id: int) -> list[Document]:
        return [document for document in self._rows if document.client_id == client_id]

    def save(self, document: Document) -> Document:
        document.id = self._next_id
        self._next_id += 1
        self._rows.append(document)
        return document


class InMemoryDepositAddressRepository(DepositAddressRepository):
    def __init__(self) -> None:
        self._rows: dict[int, DepositAddress] = {}
        self._next_id = 1

    def list_by_client(self, client_id: int) -> list[DepositAddress]:
        return [row for row in self._rows.values() if row.client_id == client_id]

    def get_by_client_and_currency(self, client_id: int, currency: CryptoCurrency) -> DepositAddress | None:
        return next(
            (row for row in self._rows.values() if row.client_id == client_id and row.currency == currency), None
        )

    def save(self, deposit_address: DepositAddress) -> DepositAddress:
        if deposit_address.id is None:
            deposit_address.id = self._next_id
            self._next_id += 1
        self._rows[deposit_address.id] = deposit_address
        return deposit_address

    def delete(self, deposit_address_id: int) -> None:
        self._rows.pop(deposit_address_id, None)


class InMemoryAdminInviteRepository(AdminInviteRepository):
    def __init__(self) -> None:
        self._rows: dict[str, AdminInvite] = {}
        self._next_id = 1

    def get_by_token(self, token: str) -> AdminInvite | None:
        return self._rows.get(token)

    def list_by_owner(self, owner_id: int) -> list[AdminInvite]:
        return [invite for invite in self._rows.values() if invite.owner_id == owner_id]

    def save(self, invite: AdminInvite) -> AdminInvite:
        if invite.id is None:
            invite.id = self._next_id
            self._next_id += 1
        self._rows[invite.token] = invite
        return invite


class InMemoryProductRepository(ProductRepository):
    def __init__(self) -> None:
        self._rows: dict[int, Product] = {}
        self._next_id = 1

    def list_all(self) -> list[Product]:
        return list(self._rows.values())

    def get_by_id(self, product_id: int) -> Product | None:
        return self._rows.get(product_id)

    def save(self, product: Product) -> Product:
        if product.id is None:
            product.id = self._next_id
            self._next_id += 1
        self._rows[product.id] = product
        return product

    def delete(self, product_id: int) -> None:
        self._rows.pop(product_id, None)


class FakeDocumentStorage(DocumentStoragePort):
    def __init__(self) -> None:
        self.uploaded: dict[str, bytes] = {}

    def upload(self, path: str, content: bytes, content_type: str) -> None:
        self.uploaded[path] = content

    def create_download_url(self, path: str, expires_in_seconds: int = 3600) -> str:
        return f"https://fake.storage/{path}"
