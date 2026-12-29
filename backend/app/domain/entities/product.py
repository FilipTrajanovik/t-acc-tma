from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.domain.value_objects.money import Money


@dataclass
class Product:
    id: int | None
    name: str
    image_url: str
    price: Money
    created_at: datetime | None = None
