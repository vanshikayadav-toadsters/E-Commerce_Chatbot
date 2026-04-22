from fastapi import APIRouter

from app.core.dependencies import DbSession
from app.schemas.category import CategoryRead
from app.services import category as category_service

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryRead])
async def list_categories(db: DbSession) -> list[CategoryRead]:
    return await category_service.list_categories(db)
