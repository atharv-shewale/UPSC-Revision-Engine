"""
Shared Pydantic schemas with validation for API endpoints.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class ChatRequest(BaseModel):
    """Validated chat query request."""
    query: str = Field(
        ..., 
        min_length=1, 
        max_length=2000,
        description="User query (1-2000 characters)"
    )
    resource_id: Optional[int] = Field(
        None, 
        gt=0,
        description="Optional specific resource to query"
    )
    
    @field_validator('query')
    def query_not_only_whitespace(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be only whitespace")
        return v.strip()


class UploadResourceRequest(BaseModel):
    """Validated resource upload request."""
    title: str = Field(
        ..., 
        min_length=3, 
        max_length=255,
        description="Resource title (3-255 characters)"
    )
    
    @field_validator('title')
    def title_not_only_whitespace(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be only whitespace")
        return v.strip()


class ChatResponse(BaseModel):
    """Chat endpoint response format."""
    answer: str
    sources: list[int] = []
    related_topics: list[str] = []
    confidence: Optional[float] = None


class ResourceResponse(BaseModel):
    """Resource object response."""
    id: int
    title: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Standard error response format."""
    detail: str
    error_code: Optional[str] = None
    request_id: Optional[str] = None
