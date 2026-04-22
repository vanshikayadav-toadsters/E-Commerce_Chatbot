from fastapi import APIRouter, Query

from app.core.dependencies import DbSession
from app.schemas.product import ProductListRead, ProductRead
from app.services import product as product_service
from app.utils.pagination import PageParams

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductListRead)
async def list_products(
    db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_slug: str | None = None,
    q: str | None = None,
) -> ProductListRead:
    params = PageParams(page=page, page_size=page_size)
    return await product_service.list_products(db, params, category_slug, q)


@router.get("/{slug}", response_model=ProductRead)
async def get_product(slug: str, db: DbSession) -> ProductRead:
    return await product_service.get_product_by_slug(db, slug)
