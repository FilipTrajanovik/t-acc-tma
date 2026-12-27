from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError, PermissionDeniedError
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, require_role
from app.interfaces.schemas.client import ClientSummaryResponse
from app.interfaces.schemas.role import AssignRoleRequest
from app.interfaces.schemas.user import UserSummaryResponse

router = APIRouter(prefix="/owner", tags=["owner"])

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
