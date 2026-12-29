from fastapi import APIRouter, Depends, HTTPException, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, get_current_user, require_role
from app.interfaces.schemas.product import ProductResponse, UpsertProductRequest

router = APIRouter(prefix="/shop", tags=["shop"])

_requires_owner_or_superadmin = require_role(Role.OWNER, Role.SUPERADMIN)


def _product_response(product) -> ProductResponse:
    return ProductResponse(
        id=product.id,
        name=product.name,
        image_url=product.image_url,
        price_cents=product.price.cents,
        currency=product.price.currency,
        created_at=product.created_at,
    )


@router.get("/products", response_model=list[ProductResponse])
def list_products(
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> list[ProductResponse]:
    products = container.manage_products().list_all()
    return [_product_response(product) for product in products]


@router.post("/products", response_model=ProductResponse)
def create_product(
    body: UpsertProductRequest,
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> ProductResponse:
    product = container.manage_products().create(body.name, body.image_url, Money(body.price_cents, body.currency))
    return _product_response(product)


@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    body: UpsertProductRequest,
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> ProductResponse:
    try:
        product = container.manage_products().update(
            product_id, body.name, body.image_url, Money(body.price_cents, body.currency)
        )
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return _product_response(product)


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> None:
    try:
        container.manage_products().delete(product_id)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
