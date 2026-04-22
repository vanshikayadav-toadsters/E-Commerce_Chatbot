from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat import Chat 

class ChatService:

    async def get_or_create_chat(self, db:AsyncSession, user_id):

        result = await db.execute(
            select(Chat).where(Chat.user_id == user_id)
        )

        chat = result.scalar_one_or_none()

        if chat:
            return chat
        
        chat = Chat(user_id=user_id)
        db.add(chat)
        await db.flush()
        await db.refresh(chat)

        return chat 
    
chat_service = ChatService()