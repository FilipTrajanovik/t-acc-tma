from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError
from app.domain.value_objects.money import Money
from app.interfaces.api.deps import get_container, get_current_user
from app.interfaces.schemas.client import ClientSummaryResponse, WithdrawalRequest, WithdrawalResponse
from app.interfaces.schemas.document import DocumentResponse

router = APIRouter(prefix="/me", tags=["me"])


def _client_for(container: Container, user: AuthenticatedUser):
    client = container.clients.get_by_user_id(user.id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No client account linked to this user")
    return client


@router.get("/account", response_model=ClientSummaryResponse)
def get_my_account(
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> ClientSummaryResponse:
    client = _client_for(container, user)
    return ClientSummaryResponse(
        id=client.id,
        display_name=user.display_name,
        balance_cents=client.balance.cents,
        currency=client.balance.currency,
        fee_cents=client.fee.cents,
        fee_paid=client.fee_paid,
    )


@router.post("/withdrawals", response_model=WithdrawalResponse)
def request_withdrawal(
    body: WithdrawalRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> WithdrawalResponse:
    client = _client_for(container, user)
    try:
        result = container.request_withdrawal().execute(client.id, Money(body.amount_cents, body.currency))
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

    if result.allowed:
        admin = container.users.get_by_id(client.admin_id)
        if admin is not None:
            container.bot_client.send_message(
                admin.telegram_id,
                f"{user.display_name} requested a withdrawal of {body.amount_cents / 100:.2f} {body.currency}.",
            )

    return WithdrawalResponse(
        allowed=result.allowed, reason=result.reason, message=result.message, withdrawal_id=result.withdrawal_id
    )


@router.get("/documents", response_model=list[DocumentResponse])
def list_my_documents(
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> list[DocumentResponse]:
    client = _client_for(container, user)
    pairs = container.manage_documents().list_for_client(client.id)
    return [
        DocumentResponse(id=document.id, filename=document.filename, uploaded_at=document.uploaded_at, download_url=url)
        for document, url in pairs
    ]


@router.get("/contact-admin")
def get_admin_contact(
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> dict[str, str]:
    client = _client_for(container, user)
    admin = container.users.get_by_id(client.admin_id)
    if admin is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin not found")
    return {"deep_link": f"tg://user?id={admin.telegram_id}"}
