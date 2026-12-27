from fastapi import APIRouter, Depends, HTTPException, status

from app.application.use_cases.complete_onboarding import OnboardingSubmission
from app.container import Container
from app.domain.exceptions import InvalidInviteError
from app.interfaces.api.deps import get_container
from app.interfaces.schemas.invite import OnboardingRequest

router = APIRouter(prefix="/invites", tags=["invites"])


@router.post("/complete")
def complete_onboarding(
    body: OnboardingRequest,
    container: Container = Depends(get_container),
) -> dict[str, int]:
    submission = OnboardingSubmission(
        invite_token=body.invite_token,
        telegram_id=body.telegram_id,
        display_name=body.display_name,
        phone=body.phone,
        email=body.email,
    )
    try:
        client = container.complete_onboarding().execute(submission)
    except InvalidInviteError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    return {"client_id": client.id}
