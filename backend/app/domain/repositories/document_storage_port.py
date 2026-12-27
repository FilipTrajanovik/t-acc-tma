from __future__ import annotations

from abc import ABC, abstractmethod


class DocumentStoragePort(ABC):
    """Boundary to the blob storage backend (Supabase Storage in production)."""

    @abstractmethod
    def upload(self, path: str, content: bytes, content_type: str) -> None: ...

    @abstractmethod
    def create_download_url(self, path: str, expires_in_seconds: int = 3600) -> str: ...
