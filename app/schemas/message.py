from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

class MessageCreate(BaseModel):
    chat_id:UUID
    content:str
    sender_type:str

class MessageRead(BaseModel):
    id:UUID
    chat_id:UUID
    sender_id:UUID
    content:str
    is_read:bool
    created_at:datetime

    class Config:
        from_attributes = True


