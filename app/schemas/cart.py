from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.product import ProductRead


class CartItemRead(BaseModel):
    id: UUID
    product_id: UUID
    quantity: int
    product: ProductRead

    model_config = {"from_attributes": True}


class CartRead(BaseModel):
    id: UUID
    items: list[CartItemRead]
    total_amount: Decimal


class CartItemAdd(BaseModel):
    product_id: UUID
    quantity: int = Field(..., ge=1)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1)
