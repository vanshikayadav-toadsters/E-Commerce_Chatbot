from fastapi import APIRouter, status

from app.core.dependencies import DbSession
from app.schemas.user import LoginRequest, RefreshRequest, TokenPair, UserCreate, UserRead
from app.services.auth import (
    authenticate_user,
    build_token_pair,
    refresh_access_token,
    register_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, db: DbSession) -> UserRead:
    return await register_user(db, data)


@router.post("/login", response_model=TokenPair)
async def login(data: LoginRequest, db: DbSession) -> TokenPair:
    user = await authenticate_user(db, data)
    return build_token_pair(user.id)


@router.post("/refresh", response_model=TokenPair)
async def refresh_tokens(data: RefreshRequest, db: DbSession) -> TokenPair:
    return await refresh_access_token(db, data.refresh_token)
