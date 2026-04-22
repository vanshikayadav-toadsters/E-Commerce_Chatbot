from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.address import Address
from app.models.order import Order
from app.models.user import User
from app.schemas.address import AddressCreate, AddressRead, AddressUpdate
from app.schemas.user import UserRead, UserUpdate


async def get_profile(user: User) -> UserRead:
    return UserRead.model_validate(user)


async def update_profile(db: AsyncSession, user: User, data: UserUpdate) -> UserRead:
    if data.name is not None:
        user.name = data.name
    if data.phone is not None:
        user.phone = data.phone
    await db.flush()
    await db.refresh(user)
    return UserRead.model_validate(user)


async def list_addresses(db: AsyncSession, user: User) -> list[AddressRead]:
    result = await db.execute(
        select(Address).where(Address.user_id == user.id).order_by(Address.is_default.desc())
    )
    rows = result.scalars().all()
    return [AddressRead.model_validate(a) for a in rows]


async def create_address(db: AsyncSession, user: User, data: AddressCreate) -> AddressRead:
    if data.is_default:
        await db.execute(
            update(Address).where(Address.user_id == user.id).values(is_default=False)
        )
    address = Address(
        user_id=user.id,
        line1=data.line1,
        line2=data.line2,
        city=data.city,
        state=data.state,
        pincode=data.pincode,
        country=data.country,
        is_default=data.is_default,
    )
    db.add(address)
    await db.flush()
    await db.refresh(address)
    return AddressRead.model_validate(address)


async def update_address(
    db: AsyncSession, user: User, address_id: UUID, data: AddressUpdate
) -> AddressRead:
    result = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    address = result.scalar_one_or_none()
    if address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    if data.is_default is True:
        await db.execute(
            update(Address).where(Address.user_id == user.id).values(is_default=False)
        )
    if data.line1 is not None:
        address.line1 = data.line1
    if data.line2 is not None:
        address.line2 = data.line2
    if data.city is not None:
        address.city = data.city
    if data.state is not None:
        address.state = data.state
    if data.pincode is not None:
        address.pincode = data.pincode
    if data.country is not None:
        address.country = data.country
    if data.is_default is not None:
        address.is_default = data.is_default
    await db.flush()
    await db.refresh(address)
    return AddressRead.model_validate(address)


async def delete_address(db: AsyncSession, user: User, address_id: UUID) -> None:
    result = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    address = result.scalar_one_or_none()
    if address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    used = await db.scalar(
        select(func.count()).select_from(Order).where(Order.address_id == address_id)
    )
    if used and used > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete address used by existing orders",
        )
    await db.delete(address)
