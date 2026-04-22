from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.address import AddressCreate, AddressRead, AddressUpdate
from app.schemas.user import UserRead, UserUpdate
from app.services import user as user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def read_me(user: CurrentUser) -> UserRead:
    return await user_service.get_profile(user)


@router.put("/me", response_model=UserRead)
async def update_me(data: UserUpdate, user: CurrentUser, db: DbSession) -> UserRead:
    return await user_service.update_profile(db, user, data)


@router.get("/me/addresses", response_model=list[AddressRead])
async def list_my_addresses(user: CurrentUser, db: DbSession) -> list[AddressRead]:
    return await user_service.list_addresses(db, user)


@router.post("/me/addresses", response_model=AddressRead, status_code=status.HTTP_201_CREATED)
async def create_my_address(data: AddressCreate, user: CurrentUser, db: DbSession) -> AddressRead:
    return await user_service.create_address(db, user, data)


@router.put("/me/addresses/{address_id}", response_model=AddressRead)
async def update_my_address(
    address_id: UUID,
    data: AddressUpdate,
    user: CurrentUser,
    db: DbSession,
) -> AddressRead:
    return await user_service.update_address(db, user, address_id, data)


@router.delete("/me/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_address(address_id: UUID, user: CurrentUser, db: DbSession) -> None:
    await user_service.delete_address(db, user, address_id)
