from pydantic import BaseModel


class InviteResponse(BaseModel):
    token: str
    deep_link: str


class ClaimInviteRequest(BaseModel):
    telegram_id: int
    display_name: str
    email: str


class InviteStatusResponse(BaseModel):
    status: str
