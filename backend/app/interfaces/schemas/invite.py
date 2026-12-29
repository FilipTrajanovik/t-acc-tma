from datetime import datetime

from pydantic import BaseModel


class InviteResponse(BaseModel):
    token: str
    deep_link: str


class InviteSummaryResponse(BaseModel):
    id: int
    token: str
    status: str
    display_name: str | None
    email: str | None
    created_at: datetime | None


class ClaimInviteRequest(BaseModel):
    telegram_id: int
    display_name: str
    email: str


class InviteStatusResponse(BaseModel):
    status: str


class AdminInviteResponse(BaseModel):
    token: str
    deep_link: str
