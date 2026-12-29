from __future__ import annotations

from app.domain.entities.product import Product
from app.domain.exceptions import NotFoundError
from app.domain.repositories.product_repository import ProductRepository
from app.domain.value_objects.money import Money


class ManageProducts:
    """Owner/superadmin configures the shop catalog; any signed-in user lists it."""

    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def list_all(self) -> list[Product]:
        return self._products.list_all()

    def create(self, name: str, image_url: str, price: Money) -> Product:
        return self._products.save(Product(id=None, name=name, image_url=image_url, price=price))

    def update(self, product_id: int, name: str, image_url: str, price: Money) -> Product:
        existing = self._products.get_by_id(product_id)
        if existing is None:
            raise NotFoundError(f"Product {product_id} not found")
        existing.name = name
        existing.image_url = image_url
        existing.price = price
        return self._products.save(existing)

    def delete(self, product_id: int) -> None:
        if self._products.get_by_id(product_id) is None:
            raise NotFoundError(f"Product {product_id} not found")
        self._products.delete(product_id)
