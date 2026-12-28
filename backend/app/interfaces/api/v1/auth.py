from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.application.use_cases.authenticate_telegram_user import TelegramProfile
from app.container import Container
from app.infrastructure.telegram.init_data_verifier import InvalidInitDataError
from app.interfaces.api.deps import get_container
from app.interfaces.schemas.auth import SessionResponse, TelegramAuthRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/telegram", response_model=SessionResponse)
def authenticate_with_telegram(
    body: TelegramAuthRequest,
    container: Container = Depends(get_container),
) -> SessionResponse:
    try:
        identity = container.init_data_verifier.verify(body.init_data)
    except InvalidInitDataError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)) from error

    display_name = " ".join(filter(None, [identity.first_name, identity.last_name])) or f"User {identity.telegram_id}"
    profile = TelegramProfile(telegram_id=identity.telegram_id, display_name=display_name, username=identity.username)
    user = container.authenticate_telegram_user().execute(profile)

    token = container.jwt_sessions.issue(
        AuthenticatedUser(id=user.id, telegram_id=user.telegram_id, role=user.role, display_name=user.display_name)
    )
    return SessionResponse(token=token, role=user.role.value, display_name=user.display_name)
