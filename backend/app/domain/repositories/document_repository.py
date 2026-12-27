from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.document import Document


class DocumentRepository(ABC):
    @abstractmethod
    def list_by_client(self, client_id: int) -> list[Document]: ...

    @abstractmethod
    def save(self, document: Document) -> Document: ...
