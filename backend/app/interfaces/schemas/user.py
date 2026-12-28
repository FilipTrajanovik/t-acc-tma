from pydantic import BaseModel


class ProfileResponse(BaseModel):
    id: int
    telegram_id: int
    role: str
    display_name: str
    email: str | None
    phone: str | None


class UpdateProfileRequest(BaseModel):
    display_name: str
    email: str | None = None
    phone: str | None = None


class UserSummaryResponse(BaseModel):
    id: int
    telegram_id: int
    role: str
    display_name: str
    email: str | None
    phone: str | None


class ContactAdminMessageRequest(BaseModel):
    text: str
