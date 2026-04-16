from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

class ResourceBase(BaseModel):
    title: str
    resource_type: str = "pdf"
    status: str = "PENDING"

class ResourceCreate(ResourceBase):
    pass

class Resource(ResourceBase):
    id: int
    file_path: Optional[str] = None
    source_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ResourceList(BaseModel):
    resources: List[Resource]
