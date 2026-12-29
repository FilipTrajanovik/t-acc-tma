from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.product import Product


class ProductRepository(ABC):
    @abstractmethod
    def list_all(self) -> list[Product]: ...

    @abstractmethod
    def get_by_id(self, product_id: int) -> Product | None: ...

    @abstractmethod
    def save(self, product: Product) -> Product: ...

    @abstractmethod
    def delete(self, product_id: int) -> None: ...
