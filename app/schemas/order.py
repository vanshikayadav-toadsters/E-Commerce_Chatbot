from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.address import AddressRead


class OrderItemRead(BaseModel):
    id: UUID
    product_id: UUID
    quantity: int
    unit_price: Decimal
    product_name: str | None = None

    model_config = {"from_attributes": True}


class OrderRead(BaseModel):
    id: UUID
    user_id: UUID
    address_id: UUID
    status: str
    total_amount: Decimal
    razorpay_order_id: str | None
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemRead] = Field(default_factory=list)
    address: AddressRead | None = None

    model_config = {"from_attributes": True}


class OrderCreateRequest(BaseModel):
    address_id: UUID
