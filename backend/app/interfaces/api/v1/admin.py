from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, require_role
from app.interfaces.schemas.client import ClientSummaryResponse, SetBalanceRequest, SetFeeRequest
from app.interfaces.schemas.document import DocumentResponse
from app.interfaces.schemas.invite import InviteResponse
from app.settings import settings

router = APIRouter(prefix="/admin", tags=["admin"])

_requires_admin = require_role(Role.ADMIN, Role.SUPERADMIN, Role.OWNER)


@router.post("/invites", response_model=InviteResponse)
def create_invite(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> InviteResponse:
    invite = container.create_invite().execute(admin_id=user.id)
    deep_link = f"https://t.me/{settings.telegram_bot_username}?startapp=invite_{invite.token}"
    return InviteResponse(token=invite.token, deep_link=deep_link)


@router.get("/clients", response_model=list[ClientSummaryResponse])
def list_my_clients(
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> list[ClientSummaryResponse]:
    summaries = container.list_clients().for_admin(user.id)
    return [ClientSummaryResponse(**summary.__dict__) for summary in summaries]


@router.put("/clients/{client_id}/balance", response_model=ClientSummaryResponse)
def set_client_balance(
    client_id: int,
    body: SetBalanceRequest,
    user: AuthenticatedUser = Depends(_requires_admin),
    container: Container = Depends(get_container),
) -> ClientSummaryResponse:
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
    content = await file.read()
    document = container.manage_documents().upload(client_id, user.id, file.filename, content)
    download_url = container.storage.create_download_url(document.storage_path)
    return DocumentResponse(id=document.id, filename=document.filename, uploaded_at=document.uploaded_at, download_url=download_url)
