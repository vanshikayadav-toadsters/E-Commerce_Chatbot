from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.cart import CartItemAdd, CartItemUpdate, CartRead
from app.services import cart as cart_service

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartRead)
async def get_cart(user: CurrentUser, db: DbSession) -> CartRead:
    return await cart_service.get_cart(db, user)


@router.post("/items", response_model=CartRead)
async def add_item(data: CartItemAdd, user: CurrentUser, db: DbSession) -> CartRead:
    return await cart_service.add_cart_item(db, user, data)


@router.put("/items/{item_id}", response_model=CartRead)
async def update_item(
    item_id: UUID,
    data: CartItemUpdate,
    user: CurrentUser,
    db: DbSession,
) -> CartRead:
    return await cart_service.update_cart_item(db, user, item_id, data)


@router.delete("/items/{item_id}", response_model=CartRead)
async def remove_item(item_id: UUID, user: CurrentUser, db: DbSession) -> CartRead:
    return await cart_service.remove_cart_item(db, user, item_id)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def clear_cart(user: CurrentUser, db: DbSession) -> None:
    await cart_service.clear_cart(db, user)
