from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
import uuid
from models.common import PyObjectId

ROOT_PARENT_ID = "00000000-0000-0000-0000-000000000000"

class MessageDB(BaseModel):
    """Mirrors the messages collection exactly."""
    id: Optional[PyObjectId] = Field(None, alias="_id")
    user: str
    messageId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversationId: str
    parentMessageId: str = ROOT_PARENT_ID
    role: str                           # "user" | "assistant"
    sender: str                         # "User" | model name e.g. "gemma3:4b"
    text: str = ""                      # plain text content
    content: Optional[List[Any]] = None # structured content blocks (attachments etc.)
    model: Optional[str] = None         # null for user msgs, model name for assistant
    endpoint: str = "ollama"
    tokenCount: Optional[int] = None
    error: bool = False
    unfinished: bool = False
    isCreatedByUser: bool = False
    files: Optional[List[Any]] = []
    attachments: Optional[List[Any]] = []
    expiredAt: Optional[datetime] = None
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True   # allows both "_id" and "id"
        arbitrary_types_allowed = True

class MessageCreate(BaseModel):
    """What the frontend sends when creating a user message."""
    text: str
    conversationId: Optional[str] = None
    parentMessageId: str = ROOT_PARENT_ID
    model: str
    endpoint: str = "ollama"
    # frontend may send these:
    overrideParentMessageId: Optional[str] = None
    files: Optional[List[Any]] = []