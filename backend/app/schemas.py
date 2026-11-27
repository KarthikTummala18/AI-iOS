from pydantic import BaseModel, Field
from typing import Optional

class DocumentOut(BaseModel):
    id: str
    filename: str
    created_at: str

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=4000)
    document_ids: Optional[list[str]] = None

class SourceOut(BaseModel):
    document_id: str
    filename: str
    page_number: int
    excerpt: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
