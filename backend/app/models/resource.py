from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

class Resource(Base):
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    resource_type = Column(String)  # 'pdf', 'web', 'text'
    file_path = Column(String, nullable=True) # Path to stored file
    source_url = Column(String, nullable=True) # If scraped
    content_text = Column(Text, nullable=True) # Extracted text (larger field)
    status = Column(String, default="PENDING", index=True) # PENDING, PROCESSING, COMPLETED, FAILED
    error_message = Column(Text, nullable=True)  # Store error details for debugging
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    owner_id = Column(Integer, ForeignKey("user.id"), index=True)
    owner = relationship("User", back_populates="resources")
    
    # Add composite indexes for common query patterns
    __table_args__ = (
        Index('idx_resource_owner_status', 'owner_id', 'status'),  # Query user's processing resources
        Index('idx_resource_created_at_status', 'created_at', 'status'),  # Query recent uploads
    )
