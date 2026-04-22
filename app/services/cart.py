from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import CartItemAdd, CartItemRead, CartItemUpdate, CartRead
from app.schemas.product import ProductRead


async def get_or_create_cart(db: AsyncSession, user: User) -> Cart:
    result = await db.execute(select(Cart).where(Cart.user_id == user.id))
    cart = result.scalar_one_or_none()
    if cart is None:
        cart = Cart(user_id=user.id)
        db.add(cart)
        await db.flush()
        await db.refresh(cart)
    return cart


async def get_cart(db: AsyncSession, user: User) -> CartRead:
    cart = await get_or_create_cart(db, user)
    result = await db.execute(
        select(CartItem)
        .where(CartItem.cart_id == cart.id)
        .options(selectinload(CartItem.product))
    )
    items_rows = result.scalars().all()
    items: list[CartItemRead] = []
    total_amount = Decimal("0")
    for row in items_rows:
        if row.product is None or not row.product.is_active:
            continue
        line = Decimal(row.quantity) * row.product.price
        total_amount += line
        items.append(
            CartItemRead(
                id=row.id,
                product_id=row.product_id,
                quantity=row.quantity,
                product=ProductRead.model_validate(row.product),
            )
        )
    return CartRead(id=cart.id, items=items, total_amount=total_amount)


async def add_cart_item(db: AsyncSession, user: User, data: CartItemAdd) -> CartRead:
    cart = await get_or_create_cart(db, user)
    product_result = await db.execute(
        select(Product).where(Product.id == data.product_id, Product.is_active.is_(True))
    )
    product = product_result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    if product.stock < data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient stock",
        )
    existing = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.product_id == data.product_id,
        )
    )
    item = existing.scalar_one_or_none()
    if item is None:
        item = CartItem(cart_id=cart.id, product_id=data.product_id, quantity=data.quantity)
        db.add(item)
    else:
        new_qty = item.quantity + data.quantity
        if product.stock < new_qty:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient stock",
            )
        item.quantity = new_qty
    await db.flush()
    return await get_cart(db, user)


async def update_cart_item(
    db: AsyncSession, user: User, item_id: UUID, data: CartItemUpdate
) -> CartRead:
    cart = await get_or_create_cart(db, user)
    result = await db.execute(
        select(CartItem)
        .where(CartItem.id == item_id, CartItem.cart_id == cart.id)
        .options(selectinload(CartItem.product))
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
    if item.product is None or not item.product.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product unavailable")
    if item.product.stock < data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient stock",
        )
    item.quantity = data.quantity
    await db.flush()
    return await get_cart(db, user)


async def remove_cart_item(db: AsyncSession, user: User, item_id: UUID) -> CartRead:
    cart = await get_or_create_cart(db, user)
    result = await db.execute(
        select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id)
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
    await db.delete(item)
    await db.flush()
    return await get_cart(db, user)


async def clear_cart(db: AsyncSession, user: User) -> None:
    cart = await get_or_create_cart(db, user)
    await db.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
    await db.flush()
