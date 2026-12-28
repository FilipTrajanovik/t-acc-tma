from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.value_objects.role import Role
from app.infrastructure.db.session import get_db_session

_bearer = HTTPBearer()


def get_container(session: Session = Depends(get_db_session)) -> Container:
    return Container(session=session)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    container: Container = Depends(get_container),
) -> AuthenticatedUser:
    try:
        authenticated = container.jwt_sessions.verify(credentials.credentials)
    except Exception as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session") from error

    # A deleted user's token still verifies (it's just a signature check), so
    # confirm the row still exists — otherwise force them back through sign-in.
    if container.users.get_by_id(authenticated.id) is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account no longer exists")
    return authenticated


def require_role(*allowed: Role) -> Callable[[AuthenticatedUser], AuthenticatedUser]:
    def _check(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if user.role not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this resource")
        return user

    return _check
