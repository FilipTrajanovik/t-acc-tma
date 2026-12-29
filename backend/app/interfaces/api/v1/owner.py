from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, require_role
from app.interfaces.schemas.client import ClientSummaryResponse, ReassignClientAdminRequest
from app.interfaces.schemas.invite import AdminInviteResponse
from app.interfaces.schemas.role import AssignRoleRequest
from app.interfaces.schemas.user import UserSummaryResponse
from app.settings import settings

router = APIRouter(prefix="/owner", tags=["owner"])


@router.post("/admin-invites", response_model=AdminInviteResponse)
def create_admin_invite(
    user: AuthenticatedUser = Depends(require_role(Role.OWNER)),
    container: Container = Depends(get_container),
) -> AdminInviteResponse:
    invite = container.create_admin_invite().execute(owner_id=user.id)
    bot_path = settings.telegram_bot_username
    if settings.telegram_mini_app_short_name:
        bot_path = f"{bot_path}/{settings.telegram_mini_app_short_name}"
    deep_link = f"https://t.me/{bot_path}?startapp=admin_{invite.token}"
    return AdminInviteResponse(token=invite.token, deep_link=deep_link)

_requires_owner_or_superadmin = require_role(Role.OWNER, Role.SUPERADMIN)


@router.post("/roles")
def assign_role(
    body: AssignRoleRequest,
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> dict[str, str]:
    try:
        container.assign_role().execute(
            user.role, body.target_user_id, body.target_role, body.reports_to_user_id
        )
    except PermissionDeniedError as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return {"status": "ok"}


@router.get("/users", response_model=list[UserSummaryResponse])
def list_all_users(
    user: AuthenticatedUser = Depends(require_role(Role.OWNER)),
    container: Container = Depends(get_container),
) -> list[UserSummaryResponse]:
    summaries = container.list_users().all_users()
    return [
        UserSummaryResponse(
            id=summary.id,
            telegram_id=summary.telegram_id,
            role=summary.role.value,
            display_name=summary.display_name,
            email=summary.email,
            phone=summary.phone,
        )
        for summary in summaries
    ]


@router.get("/clients", response_model=list[ClientSummaryResponse])
def list_all_clients(
    user: AuthenticatedUser = Depends(require_role(Role.OWNER)),
    container: Container = Depends(get_container),
) -> list[ClientSummaryResponse]:
    summaries = container.list_clients().all_clients()
    return [ClientSummaryResponse(**summary.__dict__) for summary in summaries]


@router.put("/clients/{client_id}/admin", response_model=ClientSummaryResponse)
def reassign_client_admin(
    client_id: int,
    body: ReassignClientAdminRequest,
    user: AuthenticatedUser = Depends(require_role(Role.OWNER)),
    container: Container = Depends(get_container),
) -> ClientSummaryResponse:
    client = container.clients.get_by_id(client_id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Client {client_id} not found")

    new_admin = container.users.get_by_id(body.admin_user_id)
    if new_admin is None or new_admin.role not in (Role.ADMIN, Role.SUPERADMIN):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target user is not an admin")

    updated = container.manage_client_account().reassign_admin(client_id, body.admin_user_id)
    owning_user = container.users.get_by_id(updated.user_id)
    return ClientSummaryResponse(
        id=updated.id,
        display_name=owning_user.display_name if owning_user else f"Client #{updated.id}",
        balance_cents=updated.balance.cents,
        currency=updated.balance.currency,
        fee_cents=updated.fee.cents,
        fee_paid=updated.fee_paid,
        admin_id=updated.admin_id,
        admin_display_name=new_admin.display_name,
    )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    user: AuthenticatedUser = Depends(require_role(Role.OWNER)),
    container: Container = Depends(get_container),
) -> None:
    if user_id == user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete your own account")
    actor = container.users.get_by_id(user.id)
    try:
        container.delete_user().execute(actor, user_id)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
