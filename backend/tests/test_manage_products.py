import pytest

from app.application.use_cases.manage_products import ManageProducts
from app.domain.exceptions import NotFoundError
from app.domain.value_objects.money import Money
from tests.fakes import InMemoryProductRepository


def test_create_and_list_products():
    use_case = ManageProducts(InMemoryProductRepository())

    created = use_case.create("Mug", "https://example.com/mug.png", Money.from_amount(9.99))

    assert created.id is not None
    assert [p.name for p in use_case.list_all()] == ["Mug"]


def test_update_product():
    use_case = ManageProducts(InMemoryProductRepository())
    created = use_case.create("Mug", "https://example.com/mug.png", Money.from_amount(9.99))

    updated = use_case.update(created.id, "Big Mug", "https://example.com/big-mug.png", Money.from_amount(14.99))

    assert updated.name == "Big Mug"
    assert updated.price.cents == 1499


def test_update_missing_product_raises():
    use_case = ManageProducts(InMemoryProductRepository())

    with pytest.raises(NotFoundError):
        use_case.update(999, "Mug", "https://example.com/mug.png", Money.from_amount(9.99))


def test_delete_product():
    use_case = ManageProducts(InMemoryProductRepository())
    created = use_case.create("Mug", "https://example.com/mug.png", Money.from_amount(9.99))

    use_case.delete(created.id)

    assert use_case.list_all() == []


def test_delete_missing_product_raises():
    use_case = ManageProducts(InMemoryProductRepository())

    with pytest.raises(NotFoundError):
        use_case.delete(999)
