from app.models.chat import Chat
from app.models.message import Message
from sqlalchemy import select
from groq import AsyncGroq
import os
from dotenv import load_dotenv

load_dotenv()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)


async def send_message(db, chat_id, sender_id, content):

    # 1. Check chat exists
    result = await db.execute(
        select(Chat).where(Chat.id == chat_id)
    )
    chat = result.scalar_one_or_none()

    if not chat:
        raise Exception("Chat not found")

    # 2. Save USER message
    user_message = Message(
        chat_id=chat_id,
        content=content,
        sender_id=sender_id,
        sender_type="user"
    )

    db.add(user_message)
    await db.flush()

    # 3. Generate AI BOT reply
    bot_reply_text = await generate_bot_reply(content)

    # 4. Save BOT message
    bot_message = Message(
        chat_id=chat_id,
        content=bot_reply_text,
        sender_id=sender_id,
        sender_type="bot"
    )

    db.add(bot_message)
    await db.flush()

    return {
        "user_message": user_message.content,
        "bot_reply": bot_reply_text
    }


async def get_messages(db, chat_id):

    result = await db.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.created_at.asc())
    )

    messages = result.scalars().all()

    return [
        {
            "id": str(message.id),
            "chat_id": str(message.chat_id),
            "sender_id": str(message.sender_id),
            "sender_type": message.sender_type,
            "content": message.content,
            "is_read": message.is_read,
            "created_at": message.created_at
        }
        for message in messages
    ]


async def generate_bot_reply(user_message: str) -> str:
    try:
        client = AsyncGroq(
            api_key=os.getenv("GROQ_API_KEY")
        )

        response = await client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are an AI chatbot for an e-commerce website."
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    except Exception as e:
        print("GROQ ERROR:", str(e))
        return str(e)