from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.application.use_cases.complete_onboarding import InviteClaim
from app.container import Container
from app.domain.exceptions import InvalidInviteError
from app.interfaces.api.deps import get_container, get_current_user
from app.interfaces.schemas.invite import ClaimInviteRequest, InviteStatusResponse

router = APIRouter(prefix="/invites", tags=["invites"])


@router.post("/{token}/claim", response_model=InviteStatusResponse)
def claim_invite(
    token: str,
    body: ClaimInviteRequest,
    container: Container = Depends(get_container),
) -> InviteStatusResponse:
    claim = InviteClaim(invite_token=token, telegram_id=body.telegram_id, display_name=body.display_name, email=body.email)
    try:
        invite = container.claim_invite().execute(claim)
    except InvalidInviteError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    admin = container.users.get_by_id(invite.admin_id)
    if admin is not None:
        container.bot_client.send_message(
            admin.telegram_id,
            f"{body.display_name} opened your invite link and started onboarding.",
        )
    return InviteStatusResponse(status=invite.status.value)


@router.get("/{token}/status", response_model=InviteStatusResponse)
def get_invite_status(
    token: str,
    container: Container = Depends(get_container),
) -> InviteStatusResponse:
    invite = container.invites.get_by_token(token)
    if invite is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
    return InviteStatusResponse(status=invite.status.value)


@router.post("/{token}/reopened")
def notify_invite_reopened(
    token: str,
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> dict[str, str]:
    """An already-onboarded client tapped their admin's invite link again.

    They go straight to their dashboard; this just lets the admin know,
    since nothing else about the invite (already CLAIMED/USED) changes.
    """
    invite = container.invites.get_by_token(token)
    if invite is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")

    admin = container.users.get_by_id(invite.admin_id)
    if admin is not None:
        container.bot_client.send_message(
            admin.telegram_id,
            f"{user.display_name} opened your invite link again — they already have an account.",
        )
    return {"status": "ok"}
