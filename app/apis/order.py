from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.order import OrderCreateRequest, OrderRead
from app.services import order as order_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(data: OrderCreateRequest, user: CurrentUser, db: DbSession) -> OrderRead:
    return await order_service.place_order(db, user, data)


@router.get("", response_model=list[OrderRead])
async def list_orders(user: CurrentUser, db: DbSession) -> list[OrderRead]:
    return await order_service.list_orders(db, user)


@router.get("/{order_id}", response_model=OrderRead)
async def get_order(order_id: UUID, user: CurrentUser, db: DbSession) -> OrderRead:
    return await order_service.get_order(db, user, order_id)
