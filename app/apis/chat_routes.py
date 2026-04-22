from fastapi import APIRouter , Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.chat_service import chat_service
from app.core.dependencies import get_db , get_current_user

router = APIRouter(prefix="/chats", tags=["Chats"])

@router.post("/me")

async def get_my_chat(
    db:AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
):
    
    return await chat_service.get_or_create_chat(db , current_user.id)