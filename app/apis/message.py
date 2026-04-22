from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.message import MessageCreate, MessageRead
from app.services import  message_service

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.post("/send")
async def send_message(
    data: MessageCreate,
    db: DbSession,
    current_user: CurrentUser
):
    return await message_service.send_message(
        db,
        data.chat_id,
        current_user.id,
        data.content
    )


@router.get("/{chat_id}")
async def get_messages(
    chat_id:UUID,
    db:DbSession,
    current_user :CurrentUser
):

    return await message_service.get_messages(db, chat_id)

@router.get("/{chat_id}")
async def get_messages(
    chat_id: str,
    db: DbSession,
    current_user: CurrentUser
):
    return await message_service.get_messages(db, chat_id, current_user.id)


# @router.patch("/read/{chat_id}")
# async def mark_as_read(
#     chat_id: str,
#     db: DbSession,
#     current_user: CurrentUser
# ):
#     return await message_service.mark_as_read(db, chat_id)