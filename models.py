# models.py — Pydantic models matching LibreChat schema
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

class Message(BaseModel):
    messageId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversationId: str
    parentMessageId: str = "00000000-0000-0000-0000-000000000000"
    role: str  # "user" | "assistant"
    sender: str
    text: str
    children: List[str] = []
    isCreatedByUser: bool = False
    createdAt: datetime = Field(default_factory=datetime.utcnow)

class Conversation(BaseModel):
    conversationId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = "New Chat"
    user: str
    endpoint: str = "custom"
    model: str
    messages: List[str] = []
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)