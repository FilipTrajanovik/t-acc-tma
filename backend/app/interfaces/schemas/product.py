from datetime import datetime

from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: int
    name: str
    image_url: str
    price_cents: int
    currency: str
    created_at: datetime | None = None


class UpsertProductRequest(BaseModel):
    name: str
    image_url: str
    price_cents: int
    currency: str = "USD"
