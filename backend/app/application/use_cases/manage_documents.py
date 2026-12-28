from __future__ import annotations

from datetime import datetime, timezone
from pathlib import PurePosixPath

from app.domain.entities.document import Document
from app.domain.repositories.document_repository import DocumentRepository
from app.domain.repositories.document_storage_port import DocumentStoragePort


def _safe_filename(filename: str) -> str:
    """Strips any directory components so a crafted filename (e.g. containing
    "../") can't make the storage path escape the client's own folder."""
    name = PurePosixPath(filename.replace("\\", "/")).name
    return name or "document"


class ManageDocuments:
    """Admin uploads a PDF for a client; client lists and downloads their own documents."""

    def __init__(
        self,
        document_repository: DocumentRepository,
        storage: DocumentStoragePort,
    ) -> None:
        self._documents = document_repository
        self._storage = storage

    def upload(self, client_id: int, uploaded_by: int, filename: str, content: bytes) -> Document:
        safe_name = _safe_filename(filename)
        storage_path = f"clients/{client_id}/{datetime.now(timezone.utc).timestamp()}_{safe_name}"
        self._storage.upload(storage_path, content, content_type="application/pdf")
        return self._documents.save(
            Document(
                id=None,
                client_id=client_id,
                uploaded_by=uploaded_by,
                storage_path=storage_path,
                filename=safe_name,
            )
        )

    def list_for_client(self, client_id: int) -> list[tuple[Document, str]]:
        documents = self._documents.list_by_client(client_id)
        return [(document, self._storage.create_download_url(document.storage_path)) for document in documents]
