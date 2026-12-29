from __future__ import annotations

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.domain.entities.admin_invite import AdminInvite, AdminInviteStatus
from app.domain.entities.client import Client
from app.domain.entities.deposit_address import DepositAddress
from app.domain.entities.document import Document
from app.domain.entities.invite import Invite, InviteStatus
from app.domain.entities.product import Product
from app.domain.entities.user import User
from app.domain.entities.withdrawal import Withdrawal, WithdrawalStatus
from app.domain.exceptions import ConflictError
from app.domain.repositories.admin_invite_repository import AdminInviteRepository
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.deposit_address_repository import DepositAddressRepository
from app.domain.repositories.document_repository import DocumentRepository
from app.domain.repositories.invite_repository import InviteRepository
from app.domain.repositories.product_repository import ProductRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.withdrawal_repository import WithdrawalRepository
from app.domain.value_objects.crypto_currency import CryptoCurrency
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.infrastructure.db.models import (
    AdminInviteModel,
    ClientModel,
    DepositAddressModel,
    DocumentModel,
    InviteModel,
    ProductModel,
    UserModel,
    WithdrawalModel,
)


def _user_to_domain(row: UserModel) -> User:
    return User(
        id=row.id,
        telegram_id=row.telegram_id,
        role=Role(row.role),
        display_name=row.display_name,
        email=row.email,
        phone=row.phone,
        username=row.username,
        superadmin_id=row.superadmin_id,
        created_at=row.created_at,
        default_balance_cents=row.default_balance_cents,
        default_fee_cents=row.default_fee_cents,
        default_currency=row.default_currency,
        default_btc_address=row.default_btc_address,
        default_eth_address=row.default_eth_address,
        default_xrp_address=row.default_xrp_address,
        default_usdt_address=row.default_usdt_address,
    )


class SqlUserRepository(UserRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: int) -> User | None:
        row = self._session.get(UserModel, user_id)
        return _user_to_domain(row) if row else None

    def get_by_telegram_id(self, telegram_id: int) -> User | None:
        row = self._session.scalar(select(UserModel).where(UserModel.telegram_id == telegram_id))
        return _user_to_domain(row) if row else None

    def list_by_role(self, role: str) -> list[User]:
        rows = self._session.scalars(select(UserModel).where(UserModel.role == role)).all()
        return [_user_to_domain(row) for row in rows]

    def list_all(self) -> list[User]:
        rows = self._session.scalars(select(UserModel)).all()
        return [_user_to_domain(row) for row in rows]

    def save(self, user: User) -> User:
        if user.id is None:
            row = UserModel(
                telegram_id=user.telegram_id,
                role=user.role.value,
                display_name=user.display_name,
                email=user.email,
                phone=user.phone,
                username=user.username,
                superadmin_id=user.superadmin_id,
                default_balance_cents=user.default_balance_cents,
                default_fee_cents=user.default_fee_cents,
                default_currency=user.default_currency,
                default_btc_address=user.default_btc_address,
                default_eth_address=user.default_eth_address,
                default_xrp_address=user.default_xrp_address,
                default_usdt_address=user.default_usdt_address,
            )
            self._session.add(row)
        else:
            row = self._session.get(UserModel, user.id)
            row.role = user.role.value
            row.display_name = user.display_name
            row.email = user.email
            row.phone = user.phone
            row.username = user.username
            row.superadmin_id = user.superadmin_id
            row.default_balance_cents = user.default_balance_cents
            row.default_fee_cents = user.default_fee_cents
            row.default_currency = user.default_currency
            row.default_btc_address = user.default_btc_address
            row.default_eth_address = user.default_eth_address
            row.default_xrp_address = user.default_xrp_address
            row.default_usdt_address = user.default_usdt_address
        self._session.flush()
        self._session.refresh(row)
        return _user_to_domain(row)

    def delete(self, user_id: int) -> None:
        if self._session.scalar(select(ClientModel).where(ClientModel.admin_id == user_id)) is not None:
            raise ConflictError("Reassign this admin's clients before deleting them")

        client_row = self._session.scalar(select(ClientModel).where(ClientModel.user_id == user_id))
        if client_row is not None:
            self._session.execute(delete(WithdrawalModel).where(WithdrawalModel.client_id == client_row.id))
            self._session.execute(delete(DocumentModel).where(DocumentModel.client_id == client_row.id))
            self._session.execute(delete(DepositAddressModel).where(DepositAddressModel.client_id == client_row.id))
            self._session.execute(delete(ClientModel).where(ClientModel.id == client_row.id))

        self._session.execute(update(UserModel).where(UserModel.superadmin_id == user_id).values(superadmin_id=None))
        self._session.execute(update(WithdrawalModel).where(WithdrawalModel.decided_by == user_id).values(decided_by=None))
        self._session.execute(delete(InviteModel).where(InviteModel.admin_id == user_id))
        self._session.execute(delete(UserModel).where(UserModel.id == user_id))
        self._session.flush()


def _client_to_domain(row: ClientModel) -> Client:
    return Client(
        id=row.id,
        user_id=row.user_id,
        admin_id=row.admin_id,
        balance=Money(row.balance_cents, row.currency),
        fee=Money(row.fee_cents, row.currency),
        fee_paid=row.fee_paid,
        created_at=row.created_at,
    )


class SqlClientRepository(ClientRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, client_id: int) -> Client | None:
        row = self._session.get(ClientModel, client_id)
        return _client_to_domain(row) if row else None

    def get_by_user_id(self, user_id: int) -> Client | None:
        row = self._session.scalar(select(ClientModel).where(ClientModel.user_id == user_id))
        return _client_to_domain(row) if row else None

    def list_by_admin(self, admin_id: int) -> list[Client]:
        rows = self._session.scalars(select(ClientModel).where(ClientModel.admin_id == admin_id)).all()
        return [_client_to_domain(row) for row in rows]

    def list_all(self) -> list[Client]:
        rows = self._session.scalars(select(ClientModel)).all()
        return [_client_to_domain(row) for row in rows]

    def save(self, client: Client) -> Client:
        if client.id is None:
            row = ClientModel(
                user_id=client.user_id,
                admin_id=client.admin_id,
                balance_cents=client.balance.cents,
                currency=client.balance.currency,
                fee_cents=client.fee.cents,
                fee_paid=client.fee_paid,
            )
            self._session.add(row)
        else:
            row = self._session.get(ClientModel, client.id)
            row.admin_id = client.admin_id
            row.balance_cents = client.balance.cents
            row.currency = client.balance.currency
            row.fee_cents = client.fee.cents
            row.fee_paid = client.fee_paid
        self._session.flush()
        self._session.refresh(row)
        return _client_to_domain(row)


def _invite_to_domain(row: InviteModel) -> Invite:
    return Invite(
        id=row.id,
        token=row.token,
        admin_id=row.admin_id,
        status=InviteStatus(row.status),
        telegram_id=row.telegram_id,
        display_name=row.display_name,
        email=row.email,
        created_at=row.created_at,
        used_at=row.used_at,
    )


class SqlInviteRepository(InviteRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_token(self, token: str) -> Invite | None:
        """Any row for this link token, just to confirm it exists and read its admin_id —
        every claimant's row carries the same admin_id, so the oldest (the original,
        unclaimed) row is as good a representative as any."""
        row = self._session.scalar(
            select(InviteModel).where(InviteModel.token == token).order_by(InviteModel.id.asc()).limit(1)
        )
        return _invite_to_domain(row) if row else None

    def get_claim(self, token: str, telegram_id: int) -> Invite | None:
        row = self._session.scalar(
            select(InviteModel)
            .where(InviteModel.token == token, InviteModel.telegram_id == telegram_id)
            .limit(1)
        )
        return _invite_to_domain(row) if row else None

    def get_by_telegram_id_and_status(self, telegram_id: int, status: InviteStatus) -> Invite | None:
        row = self._session.scalar(
            select(InviteModel)
            .where(InviteModel.telegram_id == telegram_id, InviteModel.status == status.value)
            .limit(1)
        )
        return _invite_to_domain(row) if row else None

    def list_by_admin(self, admin_id: int) -> list[Invite]:
        rows = self._session.scalars(
            select(InviteModel).where(InviteModel.admin_id == admin_id).order_by(InviteModel.created_at.desc())
        ).all()
        return [_invite_to_domain(row) for row in rows]

    def save(self, invite: Invite) -> Invite:
        if invite.id is None:
            row = InviteModel(
                token=invite.token,
                admin_id=invite.admin_id,
                status=invite.status.value,
                telegram_id=invite.telegram_id,
                display_name=invite.display_name,
                email=invite.email,
                used_at=invite.used_at,
            )
            self._session.add(row)
        else:
            row = self._session.get(InviteModel, invite.id)
            row.status = invite.status.value
            row.telegram_id = invite.telegram_id
            row.display_name = invite.display_name
            row.email = invite.email
            row.used_at = invite.used_at
        self._session.flush()
        self._session.refresh(row)
        return _invite_to_domain(row)


def _admin_invite_to_domain(row: AdminInviteModel) -> AdminInvite:
    return AdminInvite(
        id=row.id,
        token=row.token,
        owner_id=row.owner_id,
        status=AdminInviteStatus(row.status),
        used_by_user_id=row.used_by_user_id,
        created_at=row.created_at,
        used_at=row.used_at,
    )


class SqlAdminInviteRepository(AdminInviteRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_token(self, token: str) -> AdminInvite | None:
        row = self._session.scalar(select(AdminInviteModel).where(AdminInviteModel.token == token))
        return _admin_invite_to_domain(row) if row else None

    def list_by_owner(self, owner_id: int) -> list[AdminInvite]:
        rows = self._session.scalars(
            select(AdminInviteModel)
            .where(AdminInviteModel.owner_id == owner_id)
            .order_by(AdminInviteModel.created_at.desc())
        ).all()
        return [_admin_invite_to_domain(row) for row in rows]

    def save(self, invite: AdminInvite) -> AdminInvite:
        if invite.id is None:
            row = AdminInviteModel(token=invite.token, owner_id=invite.owner_id, status=invite.status.value)
            self._session.add(row)
        else:
            row = self._session.get(AdminInviteModel, invite.id)
            row.status = invite.status.value
            row.used_by_user_id = invite.used_by_user_id
            row.used_at = invite.used_at
        self._session.flush()
        self._session.refresh(row)
        return _admin_invite_to_domain(row)


def _withdrawal_to_domain(row: WithdrawalModel) -> Withdrawal:
    return Withdrawal(
        id=row.id,
        client_id=row.client_id,
        amount=Money(row.amount_cents, row.currency),
        status=WithdrawalStatus(row.status),
        requested_at=row.requested_at,
        decided_at=row.decided_at,
        decided_by=row.decided_by,
    )


class SqlWithdrawalRepository(WithdrawalRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, withdrawal_id: int) -> Withdrawal | None:
        row = self._session.get(WithdrawalModel, withdrawal_id)
        return _withdrawal_to_domain(row) if row else None

    def list_by_client(self, client_id: int) -> list[Withdrawal]:
        rows = self._session.scalars(select(WithdrawalModel).where(WithdrawalModel.client_id == client_id)).all()
        return [_withdrawal_to_domain(row) for row in rows]

    def list_by_client_ids(self, client_ids: list[int]) -> list[Withdrawal]:
        if not client_ids:
            return []
        rows = self._session.scalars(
            select(WithdrawalModel).where(WithdrawalModel.client_id.in_(client_ids))
        ).all()
        return [_withdrawal_to_domain(row) for row in rows]

    def save(self, withdrawal: Withdrawal) -> Withdrawal:
        if withdrawal.id is None:
            row = WithdrawalModel(
                client_id=withdrawal.client_id,
                amount_cents=withdrawal.amount.cents,
                currency=withdrawal.amount.currency,
                status=withdrawal.status.value,
                decided_by=withdrawal.decided_by,
            )
            self._session.add(row)
        else:
            row = self._session.get(WithdrawalModel, withdrawal.id)
            row.amount_cents = withdrawal.amount.cents
            row.currency = withdrawal.amount.currency
            row.status = withdrawal.status.value
            row.decided_at = withdrawal.decided_at
            row.decided_by = withdrawal.decided_by
        self._session.flush()
        self._session.refresh(row)
        return _withdrawal_to_domain(row)


def _document_to_domain(row: DocumentModel) -> Document:
    return Document(
        id=row.id,
        client_id=row.client_id,
        uploaded_by=row.uploaded_by,
        storage_path=row.storage_path,
        filename=row.filename,
        uploaded_at=row.uploaded_at,
    )


class SqlDocumentRepository(DocumentRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_by_client(self, client_id: int) -> list[Document]:
        rows = self._session.scalars(select(DocumentModel).where(DocumentModel.client_id == client_id)).all()
        return [_document_to_domain(row) for row in rows]

    def save(self, document: Document) -> Document:
        row = DocumentModel(
            client_id=document.client_id,
            uploaded_by=document.uploaded_by,
            storage_path=document.storage_path,
            filename=document.filename,
        )
        self._session.add(row)
        self._session.flush()
        self._session.refresh(row)
        return _document_to_domain(row)


def _product_to_domain(row: ProductModel) -> Product:
    return Product(
        id=row.id,
        name=row.name,
        image_url=row.image_url,
        price=Money(row.price_cents, row.currency),
        created_at=row.created_at,
    )


class SqlProductRepository(ProductRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_all(self) -> list[Product]:
        rows = self._session.scalars(select(ProductModel).order_by(ProductModel.created_at.desc())).all()
        return [_product_to_domain(row) for row in rows]

    def get_by_id(self, product_id: int) -> Product | None:
        row = self._session.get(ProductModel, product_id)
        return _product_to_domain(row) if row else None

    def save(self, product: Product) -> Product:
        if product.id is None:
            row = ProductModel(
                name=product.name,
                image_url=product.image_url,
                price_cents=product.price.cents,
                currency=product.price.currency,
            )
            self._session.add(row)
        else:
            row = self._session.get(ProductModel, product.id)
            row.name = product.name
            row.image_url = product.image_url
            row.price_cents = product.price.cents
            row.currency = product.price.currency
        self._session.flush()
        self._session.refresh(row)
        return _product_to_domain(row)

    def delete(self, product_id: int) -> None:
        row = self._session.get(ProductModel, product_id)
        if row is not None:
            self._session.delete(row)
            self._session.flush()


def _deposit_address_to_domain(row: DepositAddressModel) -> DepositAddress:
    return DepositAddress(
        id=row.id,
        client_id=row.client_id,
        currency=CryptoCurrency(row.currency),
        address=row.address,
        created_at=row.created_at,
    )


class SqlDepositAddressRepository(DepositAddressRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_by_client(self, client_id: int) -> list[DepositAddress]:
        rows = self._session.scalars(
            select(DepositAddressModel).where(DepositAddressModel.client_id == client_id)
        ).all()
        return [_deposit_address_to_domain(row) for row in rows]

    def get_by_client_and_currency(self, client_id: int, currency: CryptoCurrency) -> DepositAddress | None:
        row = self._session.scalar(
            select(DepositAddressModel).where(
                DepositAddressModel.client_id == client_id, DepositAddressModel.currency == currency.value
            )
        )
        return _deposit_address_to_domain(row) if row else None

    def save(self, deposit_address: DepositAddress) -> DepositAddress:
        if deposit_address.id is None:
            row = DepositAddressModel(
                client_id=deposit_address.client_id,
                currency=deposit_address.currency.value,
                address=deposit_address.address,
            )
            self._session.add(row)
        else:
            row = self._session.get(DepositAddressModel, deposit_address.id)
            row.address = deposit_address.address
        self._session.flush()
        self._session.refresh(row)
        return _deposit_address_to_domain(row)

    def delete(self, deposit_address_id: int) -> None:
        row = self._session.get(DepositAddressModel, deposit_address_id)
        if row is not None:
            self._session.delete(row)
            self._session.flush()
