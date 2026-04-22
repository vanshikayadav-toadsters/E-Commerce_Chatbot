from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.product import Product
from app.schemas.product import ProductListRead, ProductRead
from app.utils.pagination import PageParams


async def list_products(
    db: AsyncSession,
    params: PageParams,
    category_slug: str | None,
    q: str | None,
) -> ProductListRead:
    stmt = select(Product).where(Product.is_active.is_(True))
    if category_slug:
        stmt = stmt.join(Category, Product.category_id == Category.id).where(
            Category.slug == category_slug
        )
    if q:
        q_like = f"%{q}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(q_like),
                Product.description.ilike(q_like),
                Product.slug.ilike(q_like),
            )
        )
    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar_one()
    offset = (params.page - 1) * params.page_size
    stmt = stmt.order_by(Product.created_at.desc()).offset(offset).limit(params.page_size)
    result = await db.execute(stmt)
    rows = result.scalars().unique().all()
    items = [ProductRead.model_validate(p) for p in rows]
    return ProductListRead(
        items=items,
        total=total,
        page=params.page,
        page_size=params.page_size,
    )


async def get_product_by_slug(db: AsyncSession, slug: str) -> ProductRead:
    result = await db.execute(
        select(Product).where(Product.slug == slug, Product.is_active.is_(True))
    )
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductRead.model_validate(product)
