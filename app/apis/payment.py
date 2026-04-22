from fastapi import APIRouter

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.payment import (
    PaymentCreateRequest,
    PaymentCreateResponse,
    PaymentVerifyRequest,
    PaymentVerifyResponse,
)
from app.services import payment as payment_service

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/create", response_model=PaymentCreateResponse)
async def create_payment(
    data: PaymentCreateRequest,
    user: CurrentUser,
    db: DbSession,
) -> PaymentCreateResponse:
    return await payment_service.create_razorpay_order_for_order(db, user, data.order_id)


@router.post("/verify", response_model=PaymentVerifyResponse)
async def verify_payment(
    data: PaymentVerifyRequest,
    user: CurrentUser,
    db: DbSession,
) -> PaymentVerifyResponse:
    return await payment_service.verify_razorpay_payment(
        db,
        user,
        data.razorpay_order_id,
        data.razorpay_payment_id,
        data.razorpay_signature,
    )
