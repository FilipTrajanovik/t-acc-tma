from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError
from app.domain.services.client_access_policy import ClientAccessPolicy
from app.domain.value_objects.crypto_currency import CryptoCurrency
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, require_role
from app.interfaces.schemas.client import ClientSummaryResponse, SetBalanceRequest, SetFeeRequest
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
    deep_link = f"https://t.me/{settings.telegram_bot_username}?startapp=invite_{invite.token}"
    return InviteResponse(token=invite.token, deep_link=deep_link)


@router.get("/invites", response_model=list[InviteSummaryResponse])
def list_my_invites(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[InviteSummaryResponse]:
    invites = container.invites.list_by_admin(user.id)
    return [
        InviteSummaryResponse(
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
