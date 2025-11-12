from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class QueryRequest(BaseModel):
    question: str = Field(..., description="User's question about mutual funds")


class Citation(BaseModel):
    url: str = Field(..., description="Source URL")
    title: str = Field(..., description="Document title")
    section: Optional[str] = Field(None, description="Section within document")
    last_updated: str = Field(..., description="Last updated date (Month Year)")


class QueryResponse(BaseModel):
    answer: str = Field(..., description="Answer to the question (≤3 sentences)")
    citation: Citation = Field(..., description="Source citation")
    is_advisory: bool = Field(False, description="Whether question was advisory")
    educational_link: Optional[str] = Field(None, description="Educational link for advisory questions")


class DocumentChunk(BaseModel):
    content: str
    metadata: dict
    embedding: Optional[List[float]] = None

