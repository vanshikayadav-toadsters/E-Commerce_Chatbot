from uuid import UUID

from pydantic import BaseModel, Field


class PaymentCreateRequest(BaseModel):
    order_id: UUID


class PaymentCreateResponse(BaseModel):
    order_id: UUID
    razorpay_order_id: str
    amount: int
    currency: str
    key_id: str


class PaymentVerifyRequest(BaseModel):
    razorpay_order_id: str = Field(..., max_length=100)
    razorpay_payment_id: str = Field(..., max_length=100)
    razorpay_signature: str = Field(..., max_length=255)


class PaymentVerifyResponse(BaseModel):
    success: bool
    order_id: UUID
    payment_status: str
