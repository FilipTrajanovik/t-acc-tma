from pydantic import BaseModel


class TelegramAuthRequest(BaseModel):
    init_data: str


class SessionResponse(BaseModel):
    token: str
    role: str
    display_name: str
