from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class ProductRead(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    price: Decimal
    stock: int
    category_id: UUID | None
    image_url: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductListRead(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    page_size: int
