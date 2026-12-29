from datetime import datetime, timezone
from pathlib import PurePosixPath

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.application.dto import AuthenticatedUser
from app.container import Container
from app.domain.exceptions import NotFoundError
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from app.interfaces.api.deps import get_container, get_current_user, require_role
from app.interfaces.schemas.product import ProductResponse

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


async def _upload_product_image(container: Container, file: UploadFile) -> str:
    # Strip any directory components so a crafted filename can't make the
    # storage path escape the products folder (same guard as document uploads).
    safe_name = PurePosixPath(file.filename.replace("\\", "/")).name or "image"
    storage_path = f"{datetime.now(timezone.utc).timestamp()}_{safe_name}"
    content = await file.read()
    container.product_storage.upload(storage_path, content, file.content_type or "application/octet-stream")
    return container.product_storage.public_url(storage_path)


@router.get("/products", response_model=list[ProductResponse])
def list_products(
    user: AuthenticatedUser = Depends(get_current_user),
    container: Container = Depends(get_container),
) -> list[ProductResponse]:
    products = container.manage_products().list_all()
    return [_product_response(product) for product in products]


@router.post("/products", response_model=ProductResponse)
async def create_product(
    name: str = Form(...),
    price_cents: int = Form(...),
    currency: str = Form("USD"),
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> ProductResponse:
    image_url = await _upload_product_image(container, file)
    product = container.manage_products().create(name, image_url, Money(price_cents, currency))
    return _product_response(product)


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    name: str = Form(...),
    price_cents: int = Form(...),
    currency: str = Form("USD"),
    file: UploadFile | None = File(None),
    user: AuthenticatedUser = Depends(_requires_owner_or_superadmin),
    container: Container = Depends(get_container),
) -> ProductResponse:
    if file is not None:
        image_url = await _upload_product_image(container, file)
    else:
        existing = container.products.get_by_id(product_id)
        if existing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {product_id} not found")
        image_url = existing.image_url

    try:
        product = container.manage_products().update(product_id, name, image_url, Money(price_cents, currency))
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
