from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryRead


async def list_categories(db: AsyncSession) -> list[CategoryRead]:
    result = await db.execute(select(Category).order_by(Category.name))
    rows = result.scalars().all()
    return [CategoryRead.model_validate(c) for c in rows]
