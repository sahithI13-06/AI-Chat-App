from pydantic import BaseModel
from typing import List


# ---------- Chat Thread ----------

class ThreadCreate(BaseModel):
    title: str = "New Chat"


class ThreadResponse(BaseModel):
    id: int
    title: str

    class Config:
        from_attributes = True


# ---------- Chat Message ----------

class MessageCreate(BaseModel):
    thread_id: int
    message: str


class MessageResponse(BaseModel):
    role: str
    content: str

    class Config:
        from_attributes = True


# ---------- Chat History ----------

class ChatHistory(BaseModel):
    messages: List[MessageResponse]