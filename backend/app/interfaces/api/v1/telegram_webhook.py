import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.application.use_cases.complete_onboarding import PhoneConfirmation
from app.container import Container
from app.interfaces.api.deps import get_container
from app.interfaces.schemas.telegram_webhook import TelegramUpdate
from app.settings import settings

router = APIRouter(prefix="/telegram", tags=["telegram-webhook"])


@router.post("/webhook")
def receive_update(
    update: TelegramUpdate,
    container: Container = Depends(get_container),
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict[str, str]:
    if not x_telegram_bot_api_secret_token or not hmac.compare_digest(
        x_telegram_bot_api_secret_token, settings.telegram_webhook_secret
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret")

    message = update.message
    if message is None or message.contact is None or message.from_user is None:
        return {"status": "ignored"}

    is_self_shared_contact = message.contact.user_id == message.from_user.id
    if not is_self_shared_contact:
        return {"status": "ignored"}

    container.confirm_phone_and_activate_client().execute(
        PhoneConfirmation(telegram_id=message.from_user.id, phone=message.contact.phone_number)
    )
    return {"status": "ok"}
