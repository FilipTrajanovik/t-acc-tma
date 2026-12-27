from pydantic import BaseModel


class InviteResponse(BaseModel):
    token: str
    deep_link: str


class OnboardingRequest(BaseModel):
    invite_token: str
    telegram_id: int
    display_name: str
    phone: str
    email: str
