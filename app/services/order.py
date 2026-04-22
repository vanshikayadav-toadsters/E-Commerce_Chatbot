from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.address import Address
from app.models.cart_item import CartItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.user import User
from app.schemas.address import AddressRead
from app.schemas.order import OrderCreateRequest, OrderItemRead, OrderRead
from app.services.cart import get_or_create_cart


async def place_order(db: AsyncSession, user: User, data: OrderCreateRequest) -> OrderRead:
    addr_result = await db.execute(
        select(Address).where(Address.id == data.address_id, Address.user_id == user.id)
    )
    address = addr_result.scalar_one_or_none()
    if address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")

    cart = await get_or_create_cart(db, user)
    items_result = await db.execute(
        select(CartItem)
        .where(CartItem.cart_id == cart.id)
        .options(selectinload(CartItem.product))
    )
    cart_items = items_result.scalars().all()
    if not cart_items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")

    total_amount = Decimal("0")
    for ci in cart_items:
        if ci.product is None or not ci.product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more products are unavailable",
            )
        total_amount += Decimal(ci.quantity) * ci.product.price

    locked_products: dict[UUID, Product] = {}
    for ci in cart_items:
        pr = await db.execute(
            select(Product)
            .where(Product.id == ci.product_id)
            .with_for_update()
        )
        product = pr.scalar_one_or_none()
        if product is None or not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product not found or inactive",
            )
        if product.stock < ci.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for {product.name}",
            )
        locked_products[product.id] = product

    order = Order(
        user_id=user.id,
        address_id=address.id,
        status="pending",
        total_amount=total_amount,
    )
    db.add(order)
    await db.flush()

    for ci in cart_items:
        product = locked_products[ci.product_id]
        unit_price = product.price
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=ci.quantity,
                unit_price=unit_price,
            )
        )
        product.stock -= ci.quantity

    for ci in cart_items:
        await db.delete(ci)

    await db.flush()
    return await get_order(db, user, order.id)


async def list_orders(db: AsyncSession, user: User) -> list[OrderRead]:
    result = await db.execute(
        select(Order)
        .where(Order.user_id == user.id)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.address),
        )
        .order_by(Order.created_at.desc())
    )
    orders = result.scalars().unique().all()
    return [_order_to_read(o) for o in orders]


async def get_order(db: AsyncSession, user: User, order_id: UUID) -> OrderRead:
    result = await db.execute(
        select(Order)
        .where(Order.id == order_id, Order.user_id == user.id)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.address),
        )
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return _order_to_read(order)


async def get_order_entity_for_user(db: AsyncSession, user: User, order_id: UUID) -> Order:
    result = await db.execute(
        select(Order).where(Order.id == order_id, Order.user_id == user.id)
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


def _order_to_read(order: Order) -> OrderRead:
    items_out: list[OrderItemRead] = []
    for oi in order.items:
        product_name = oi.product.name if oi.product is not None else None
        items_out.append(
            OrderItemRead(
                id=oi.id,
                product_id=oi.product_id,
                quantity=oi.quantity,
                unit_price=oi.unit_price,
                product_name=product_name,
            )
        )
    addr_read = AddressRead.model_validate(order.address) if order.address else None
    return OrderRead(
        id=order.id,
        user_id=order.user_id,
        address_id=order.address_id,
        status=order.status,
        total_amount=order.total_amount,
        razorpay_order_id=order.razorpay_order_id,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=items_out,
        address=addr_read,
    )
