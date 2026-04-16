from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base


class ConversationHistory(Base):
    """Store user conversations for context-aware responses and history UI."""
    __tablename__ = "conversation_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    sources = Column(String)  # JSON list of resource IDs
    related_topics = Column(String)  # JSON list of topics
    confidence_score = Column(Float, nullable=True)  # 0-1 score
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="conversation_history")
    
    def __repr__(self):
        return f"<ConversationHistory(id={self.id}, user_id={self.user_id}, created_at={self.created_at})>"
