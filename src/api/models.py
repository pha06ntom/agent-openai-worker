from typing import List, Optional
from pydantic import BaseModel, Field


class CreateRequest(BaseModel):
    text: str = Field(..., min_length=1)
    file_urls: List[str] = Field(default_factory=list)
    conversation_id: Optional[int] = None


class RequestResponse(BaseModel):
    id: int
    conversation_id: int
    status: str
    answer_text: Optional[str] = None
    conversation_url: Optional[str] = None


class BotTask(BaseModel):
    id: int
    conversation_id: int
    text: str
    file_urls: List[str]
    conversation_url: Optional[str] = None


class BotResult(BaseModel):
    answer_text: str
    conversation_url: Optional[str] = None