from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.application.dto import AuthenticatedUser, WithdrawalSummary
from app.application.use_cases.manage_admin_defaults import AdminDefaults
from app.container import Container
from app.domain.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.domain.services.client_access_policy import ClientAccessPolicy
from app.domain.value_objects.crypto_currency import CryptoCurrency
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, require_role
from app.interfaces.schemas.client import (
    ClientSummaryResponse,
    DefaultClientSettingsRequest,
    DefaultClientSettingsResponse,
    SendClientMessageRequest,
    SetBalanceRequest,
    SetFeeRequest,
    WithdrawalSummaryResponse,
)
from app.interfaces.schemas.deposit_address import DepositAddressResponse, SetDepositAddressRequest
from app.interfaces.schemas.document import DocumentResponse
from app.interfaces.schemas.invite import InviteResponse, InviteSummaryResponse
from app.settings import settings

router = APIRouter(prefix="/admin", tags=["admin"])

_requires_admin = require_role(Role.ADMIN, Role.SUPERADMIN, Role.OWNER)


def _authorize_client_access(user: AuthenticatedUser, client_id: int, container: Container) -> None:
    client = container.clients.get_by_id(client_id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Client {client_id} not found")
    actor = container.users.get_by_id(user.id)
    client_admin = container.users.get_by_id(client.admin_id)
    if actor is None or not ClientAccessPolicy.can_manage(actor, client, client_admin):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not manage this client")


@router.post("/invites", response_model=InviteResponse)
def create_invite(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> InviteResponse:
    invite = container.create_invite().execute(admin_id=user.id)
    # A plain t.me/<bot>?startapp=... link opens the bot's chat, not the Mini
    # App, unless the bot has a Mini App short name (BotFather -> /newapp)
    # registered for direct links — that short name must be in the URL path.
    bot_path = settings.telegram_bot_username
    if settings.telegram_mini_app_short_name:
        bot_path = f"{bot_path}/{settings.telegram_mini_app_short_name}"
    deep_link = f"https://t.me/{bot_path}?startapp=invite_{invite.token}"
    return InviteResponse(token=invite.token, deep_link=deep_link)


@router.get("/invites", response_model=list[InviteSummaryResponse])
def list_my_invites(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[InviteSummaryResponse]:
    invites = container.invites.list_by_admin(user.id)
    return [
        InviteSummaryResponse(
            id=invite.id,
            token=invite.token,
            status=invite.status.value,
            display_name=invite.display_name,
            email=invite.email,
            created_at=invite.created_at,
        )
        for invite in invites
    ]


@router.get("/clients", response_model=list[ClientSummaryResponse])
def list_my_clients(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[ClientSummaryResponse]:
    list_clients = container.list_clients()
    if user.role == Role.OWNER:
        summaries = list_clients.all_clients()
    elif user.role == Role.SUPERADMIN:
        summaries = list_clients.for_superadmin(user.id)
    else:
        summaries = list_clients.for_admin(user.id)
    return [ClientSummaryResponse(**summary.__dict__) for summary in summaries]


@router.put("/clients/{client_id}/balance", response_model=ClientSummaryResponse)
def set_client_balance(
    client_id: int,
    body: SetBalanceRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> ClientSummaryResponse:
    _authorize_client_access(user, client_id, container)
    try:
        client = container.manage_client_account().set_balance(client_id, Money(body.balance_cents, body.currency))
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    admin_user = container.users.get_by_id(client.user_id)
    return ClientSummaryResponse(
        id=client.id,
        display_name=admin_user.display_name if admin_user else f"Client #{client.id}",
        balance_cents=client.balance.cents,
        currency=client.balance.currency,
        fee_cents=client.fee.cents,
        fee_paid=client.fee_paid,
    )


@router.put("/clients/{client_id}/fee", response_model=ClientSummaryResponse)
def set_client_fee(
    client_id: int,
    body: SetFeeRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> ClientSummaryResponse:
    _authorize_client_access(user, client_id, container)
    try:
        client = container.manage_client_account().set_fee(client_id, Money(body.fee_cents, body.currency), body.paid)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    owning_user = container.users.get_by_id(client.user_id)
    return ClientSummaryResponse(
        id=client.id,
        display_name=owning_user.display_name if owning_user else f"Client #{client.id}",
        balance_cents=client.balance.cents,
        currency=client.balance.currency,
        fee_cents=client.fee.cents,
        fee_paid=client.fee_paid,
    )


@router.delete("/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> None:
    _authorize_client_access(user, client_id, container)
    client = container.clients.get_by_id(client_id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Client {client_id} not found")
    actor = container.users.get_by_id(user.id)
    try:
        container.delete_user().execute(actor, client.user_id)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except PermissionDeniedError as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error


@router.post("/clients/{client_id}/documents", response_model=DocumentResponse)
async def upload_client_document(
    client_id: int,
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> DocumentResponse:
    _authorize_client_access(user, client_id, container)
    content = await file.read()
    document = container.manage_documents().upload(client_id, user.id, file.filename, content)
    download_url = container.storage.create_download_url(document.storage_path)
    return DocumentResponse(id=document.id, filename=document.filename, uploaded_at=document.uploaded_at, download_url=download_url)


@router.get("/clients/{client_id}/deposit-addresses", response_model=list[DepositAddressResponse])
def list_client_deposit_addresses(
    client_id: int,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[DepositAddressResponse]:
    _authorize_client_access(user, client_id, container)
    addresses = container.manage_deposit_addresses().list_for_client(client_id)
    return [DepositAddressResponse(currency=a.currency, address=a.address) for a in addresses]


@router.put("/clients/{client_id}/deposit-addresses/{currency}", response_model=DepositAddressResponse)
def set_client_deposit_address(
    client_id: int,
    currency: CryptoCurrency,
    body: SetDepositAddressRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> DepositAddressResponse:
    _authorize_client_access(user, client_id, container)
    address = container.manage_deposit_addresses().set_address(client_id, currency, body.address)
    return DepositAddressResponse(currency=address.currency, address=address.address)


@router.delete("/clients/{client_id}/deposit-addresses/{currency}", status_code=status.HTTP_204_NO_CONTENT)
def remove_client_deposit_address(
    client_id: int,
    currency: CryptoCurrency,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> None:
    _authorize_client_access(user, client_id, container)
    container.manage_deposit_addresses().remove_address(client_id, currency)


@router.post("/clients/{client_id}/message")
def send_client_message(
    client_id: int,
    body: SendClientMessageRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> dict[str, str]:
    _authorize_client_access(user, client_id, container)
    client = container.clients.get_by_id(client_id)
    target_user = container.users.get_by_id(client.user_id)
    if target_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client has no linked user")
    container.bot_client.send_message(target_user.telegram_id, body.text)
    return {"status": "sent"}


def _withdrawal_summary_response(summary) -> WithdrawalSummaryResponse:
    return WithdrawalSummaryResponse(
        id=summary.id,
        client_id=summary.client_id,
        client_display_name=summary.client_display_name,
        amount_cents=summary.amount_cents,
        currency=summary.currency,
        status=summary.status,
        requested_at=summary.requested_at,
        decided_at=summary.decided_at,
        decided_by=summary.decided_by,
    )


@router.get("/withdrawals", response_model=list[WithdrawalSummaryResponse])
def list_withdrawals(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[WithdrawalSummaryResponse]:
    list_withdrawals_use_case = container.list_withdrawals()
    if user.role == Role.OWNER:
        summaries = list_withdrawals_use_case.all_withdrawals()
    elif user.role == Role.SUPERADMIN:
        summaries = list_withdrawals_use_case.for_superadmin(user.id)
    else:
        summaries = list_withdrawals_use_case.for_admin(user.id)
    return [_withdrawal_summary_response(summary) for summary in summaries]


@router.post("/withdrawals/{withdrawal_id}/approve", response_model=WithdrawalSummaryResponse)
def approve_withdrawal(
    withdrawal_id: int,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> WithdrawalSummaryResponse:
    withdrawal = container.withdrawals.get_by_id(withdrawal_id)
    if withdrawal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Withdrawal {withdrawal_id} not found")
    _authorize_client_access(user, withdrawal.client_id, container)
    try:
        decided = container.decide_withdrawal().approve(withdrawal_id, user.id)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    client = container.clients.get_by_id(decided.client_id)
    if client is not None:
        client_user = container.users.get_by_id(client.user_id)
        if client_user is not None:
            container.bot_client.send_message(
                client_user.telegram_id,
                f"Your withdrawal of {decided.amount.amount:.2f} {decided.amount.currency} was approved.",
            )
    return _withdrawal_summary_response(_to_summary_from_entity(decided, container))


def _to_summary_from_entity(withdrawal, container: Container) -> WithdrawalSummary:
    client = container.clients.get_by_id(withdrawal.client_id)
    client_user = container.users.get_by_id(client.user_id) if client else None
    display_name = client_user.display_name if client_user else f"Client #{withdrawal.client_id}"
    return WithdrawalSummary(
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


@router.post("/withdrawals/{withdrawal_id}/reject", response_model=WithdrawalSummaryResponse)
def reject_withdrawal(
    withdrawal_id: int,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> WithdrawalSummaryResponse:
    withdrawal = container.withdrawals.get_by_id(withdrawal_id)
    if withdrawal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Withdrawal {withdrawal_id} not found")
    _authorize_client_access(user, withdrawal.client_id, container)
    try:
        decided = container.decide_withdrawal().reject(withdrawal_id, user.id)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    client = container.clients.get_by_id(decided.client_id)
    if client is not None:
        client_user = container.users.get_by_id(client.user_id)
        if client_user is not None:
            container.bot_client.send_message(
                client_user.telegram_id,
                f"Your withdrawal of {decided.amount.amount:.2f} {decided.amount.currency} was rejected. Contact your admin for details.",
            )
    return _withdrawal_summary_response(_to_summary_from_entity(decided, container))


def _defaults_response(defaults: AdminDefaults) -> DefaultClientSettingsResponse:
    return DefaultClientSettingsResponse(
        default_balance_cents=defaults.balance.cents,
        default_fee_cents=defaults.fee.cents,
        currency=defaults.balance.currency,
        default_btc_address=defaults.btc_address,
        default_eth_address=defaults.eth_address,
        default_xrp_address=defaults.xrp_address,
        default_usdt_address=defaults.usdt_address,
    )


@router.get("/settings/defaults", response_model=DefaultClientSettingsResponse)
def get_default_client_settings(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> DefaultClientSettingsResponse:
    return _defaults_response(container.manage_admin_defaults().get(user.id))


@router.put("/settings/defaults", response_model=DefaultClientSettingsResponse)
def set_default_client_settings(
    body: DefaultClientSettingsRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> DefaultClientSettingsResponse:
    defaults = AdminDefaults(
        balance=Money(body.default_balance_cents, body.currency),
        fee=Money(body.default_fee_cents, body.currency),
        btc_address=body.default_btc_address or None,
        eth_address=body.default_eth_address or None,
        xrp_address=body.default_xrp_address or None,
        usdt_address=body.default_usdt_address or None,
    )
    return _defaults_response(container.manage_admin_defaults().set(user.id, defaults))
