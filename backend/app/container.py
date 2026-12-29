from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.application.use_cases.assign_role import AssignRole
from app.application.use_cases.authenticate_telegram_user import AuthenticateTelegramUser
from app.application.use_cases.claim_admin_invite import ClaimAdminInvite
from app.application.use_cases.complete_onboarding import ClaimInvite, ConfirmPhoneAndActivateClient
from app.application.use_cases.create_admin_invite import CreateAdminInvite
from app.application.use_cases.create_invite import CreateInvite
from app.application.use_cases.decide_withdrawal import DecideWithdrawal
from app.application.use_cases.delete_user import DeleteUser
from app.application.use_cases.list_clients import ListClients
from app.application.use_cases.list_users import ListUsers
from app.application.use_cases.list_withdrawals import ListWithdrawals
from app.application.use_cases.manage_admin_defaults import ManageAdminDefaults
from app.application.use_cases.manage_client_account import ManageClientAccount
from app.application.use_cases.manage_deposit_addresses import ManageDepositAddresses
from app.application.use_cases.manage_documents import ManageDocuments
from app.application.use_cases.manage_products import ManageProducts
from app.application.use_cases.request_withdrawal import RequestWithdrawal
from app.application.use_cases.update_profile import UpdateProfile
from app.infrastructure.db.repositories import (
    SqlAdminInviteRepository,
    SqlClientRepository,
    SqlDepositAddressRepository,
    SqlDocumentRepository,
    SqlInviteRepository,
    SqlProductRepository,
    SqlUserRepository,
    SqlWithdrawalRepository,
)
from app.infrastructure.storage.supabase_storage import SupabaseStorage
from app.infrastructure.telegram.bot_client import TelegramBotClient
from app.infrastructure.telegram.init_data_verifier import InitDataVerifier
from app.infrastructure.security.jwt_sessions import JwtSessionIssuer
from app.settings import settings


@dataclass
class Container:
    """Wires use cases to their infrastructure adapters for one request's DB session."""

    session: Session

    @property
    def users(self) -> SqlUserRepository:
        return SqlUserRepository(self.session)

    @property
    def clients(self) -> SqlClientRepository:
        return SqlClientRepository(self.session)

    @property
    def invites(self) -> SqlInviteRepository:
        return SqlInviteRepository(self.session)

    @property
    def admin_invites(self) -> SqlAdminInviteRepository:
        return SqlAdminInviteRepository(self.session)

    @property
    def withdrawals(self) -> SqlWithdrawalRepository:
        return SqlWithdrawalRepository(self.session)

    @property
    def documents(self) -> SqlDocumentRepository:
        return SqlDocumentRepository(self.session)

    @property
    def deposit_addresses(self) -> SqlDepositAddressRepository:
        return SqlDepositAddressRepository(self.session)

    @property
    def products(self) -> SqlProductRepository:
        return SqlProductRepository(self.session)

    @property
    def storage(self) -> SupabaseStorage:
        return SupabaseStorage(settings.supabase_url, settings.supabase_service_role_key, settings.supabase_documents_bucket)

    @property
    def product_storage(self) -> SupabaseStorage:
        return SupabaseStorage(settings.supabase_url, settings.supabase_service_role_key, settings.supabase_products_bucket)

    @property
    def init_data_verifier(self) -> InitDataVerifier:
        return InitDataVerifier(settings.telegram_bot_token)

    @property
    def bot_client(self) -> TelegramBotClient:
        return TelegramBotClient(settings.telegram_bot_token)

    @property
    def jwt_sessions(self) -> JwtSessionIssuer:
        return JwtSessionIssuer(settings.jwt_secret, settings.jwt_algorithm, settings.jwt_expires_minutes)

    def authenticate_telegram_user(self) -> AuthenticateTelegramUser:
        return AuthenticateTelegramUser(self.users)

    def create_invite(self) -> CreateInvite:
        return CreateInvite(self.invites)

    def claim_invite(self) -> ClaimInvite:
        return ClaimInvite(self.invites)

    def create_admin_invite(self) -> CreateAdminInvite:
        return CreateAdminInvite(self.admin_invites)

    def claim_admin_invite(self) -> ClaimAdminInvite:
        return ClaimAdminInvite(self.admin_invites, self.users)

    def confirm_phone_and_activate_client(self) -> ConfirmPhoneAndActivateClient:
        return ConfirmPhoneAndActivateClient(self.invites, self.users, self.clients, self.deposit_addresses)

    def manage_admin_defaults(self) -> ManageAdminDefaults:
        return ManageAdminDefaults(self.users)

    def manage_client_account(self) -> ManageClientAccount:
        return ManageClientAccount(self.clients)

    def request_withdrawal(self) -> RequestWithdrawal:
        return RequestWithdrawal(self.clients, self.withdrawals)

    def decide_withdrawal(self) -> DecideWithdrawal:
        return DecideWithdrawal(self.withdrawals, self.clients)

    def list_withdrawals(self) -> ListWithdrawals:
        return ListWithdrawals(self.withdrawals, self.clients, self.users)

    def manage_documents(self) -> ManageDocuments:
        return ManageDocuments(self.documents, self.storage)

    def assign_role(self) -> AssignRole:
        return AssignRole(self.users)

    def delete_user(self) -> DeleteUser:
        return DeleteUser(self.users, self.clients)

    def list_clients(self) -> ListClients:
        return ListClients(self.clients, self.users)

    def update_profile(self) -> UpdateProfile:
        return UpdateProfile(self.users)

    def list_users(self) -> ListUsers:
        return ListUsers(self.users)

    def manage_deposit_addresses(self) -> ManageDepositAddresses:
        return ManageDepositAddresses(self.deposit_addresses)

    def manage_products(self) -> ManageProducts:
        return ManageProducts(self.products)
