from pydantic import BaseModel, ConfigDict, Field


class TelegramContact(BaseModel):
    phone_number: str
    user_id: int | None = None


class TelegramFrom(BaseModel):
    id: int


class TelegramMessage(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_user: TelegramFrom | None = Field(default=None, alias="from")
    contact: TelegramContact | None = None


class TelegramUpdate(BaseModel):
    update_id: int
    message: TelegramMessage | None = None
