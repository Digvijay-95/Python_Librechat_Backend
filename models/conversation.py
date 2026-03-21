from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
import uuid
from models.common import PyObjectId

class ConversationDB(BaseModel):
    """Mirrors the conversations collection exactly."""
    id: Optional[PyObjectId] = Field(None, alias="_id")
    user: str
    conversationId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = "New Chat"
    endpoint: str = "ollama"
    endpointType: str = "custom"
    model: str = "gemma3:4b"
    agent_id: Optional[str] = None   # e.g. "ollama__gemma3__4b"
    messages: List[str] = []         # list of ObjectId strings (not UUIDs!)
    tags: List[str] = []
    files: List[Any] = []
    isArchived: bool = False
    resendFiles: bool = True
    expiredAt: Optional[datetime] = None
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True

class ConversationUpdate(BaseModel):
    """Partial update payload — all fields optional."""
    title: Optional[str] = None
    model: Optional[str] = None
    endpoint: Optional[str] = None
    isArchived: Optional[bool] = None
    tags: Optional[List[str]] = None