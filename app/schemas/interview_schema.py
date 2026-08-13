from app.schemas.all_schemas import InterviewSessionCreate, InterviewSessionResponse
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class ConversationCreate(BaseModel):
    session_id: int
    speaker: str
    message: str

class ConversationResponse(BaseModel):
    id: int
    session_id: int
    speaker: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True

__all__ = [
    "InterviewSessionCreate",
    "InterviewSessionResponse",
    "ConversationCreate",
    "ConversationResponse"
]
