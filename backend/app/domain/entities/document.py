from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Document:
    id: int | None
    client_id: int
    uploaded_by: int
    storage_path: str
    filename: str
    uploaded_at: datetime | None = None
