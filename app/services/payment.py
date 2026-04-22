from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.order import Order
from app.models.payment import Payment
from app.models.user import User
from app.schemas.payment import PaymentCreateResponse, PaymentVerifyResponse
from app.utils.razorpay_client import razorpay_client


async def create_razorpay_order_for_order(
    db: AsyncSession, user: User, order_id: UUID
) -> PaymentCreateResponse:
    result = await db.execute(
        select(Order)
        .where(Order.id == order_id, Order.user_id == user.id)
        .options(selectinload(Order.payment))
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not awaiting payment",
        )
    if not settings.razorpay_key_id or not settings.razorpay_key_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment provider is not configured",
        )

    amount_paise = int((order.total_amount * Decimal("100")).quantize(Decimal("1")))

    if order.payment is not None and order.payment.razorpay_order_id:
        rp_order_id = order.payment.razorpay_order_id
        order.razorpay_order_id = rp_order_id
        await db.flush()
        return PaymentCreateResponse(
            order_id=order.id,
            razorpay_order_id=rp_order_id,
            amount=amount_paise,
            currency="INR",
            key_id=settings.razorpay_key_id,
        )

    receipt = str(order.id).replace("-", "")[:40]
    rp_order = razorpay_client.order.create(
        {
            "amount": amount_paise,
            "currency": "INR",
            "receipt": receipt,
        }
    )
    rp_id = rp_order["id"]
    order.razorpay_order_id = rp_id

    if order.payment is None:
        payment = Payment(
            order_id=order.id,
            razorpay_order_id=rp_id,
            amount=order.total_amount,
            currency="INR",
            status="created",
        )
        db.add(payment)
    else:
        order.payment.razorpay_order_id = rp_id
        order.payment.amount = order.total_amount
        order.payment.status = "created"

    await db.flush()
    return PaymentCreateResponse(
        order_id=order.id,
        razorpay_order_id=rp_id,
        amount=amount_paise,
        currency="INR",
        key_id=settings.razorpay_key_id,
    )


async def verify_razorpay_payment(
    db: AsyncSession,
    user: User,
    razorpay_order_id: str,
    razorpay_payment_id: str,
    razorpay_signature: str,
) -> PaymentVerifyResponse:
    result = await db.execute(
        select(Order)
        .where(Order.user_id == user.id, Order.razorpay_order_id == razorpay_order_id)
        .options(selectinload(Order.payment))
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.payment is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment record missing",
        )

    params_dict = {
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": razorpay_payment_id,
        "razorpay_signature": razorpay_signature,
    }
    try:
        razorpay_client.utility.verify_payment_signature(params_dict)
    except Exception as exc:
        order.payment.status = "failed"
        await db.flush()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment signature",
        ) from exc

    order.payment.razorpay_payment_id = razorpay_payment_id
    order.payment.razorpay_signature = razorpay_signature
    order.payment.status = "captured"
    order.status = "confirmed"
    await db.flush()
    return PaymentVerifyResponse(
        success=True,
        order_id=order.id,
        payment_status=order.payment.status,
    )
