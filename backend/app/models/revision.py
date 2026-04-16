from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

class RevisionCard(Base):
    __tablename__ = "revision_card"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    topic = Column(String, index=True, nullable=False)
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    card_type = Column(String, nullable=False)  # concept/fact/date/formula
    
    # SM-2 Algorithm tracking fields
    ease_factor = Column(Float, default=2.5, nullable=False)
    interval_days = Column(Integer, default=1, nullable=False)
    repetitions = Column(Integer, default=0, nullable=False)
    
    # Chronological tracking
    due_date = Column(DateTime(timezone=True), default=func.now(), nullable=False, index=True)
    last_reviewed = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Traceability
    source_resource_id = Column(Integer, ForeignKey("resource.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    user = relationship("User", backref="revision_cards")
    source_resource = relationship("Resource")

class RevisionSession(Base):
    __tablename__ = "revision_session"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    cards_reviewed = Column(Integer, default=0, nullable=False)
    correct_count = Column(Integer, default=0, nullable=False)
    duration_seconds = Column(Integer, default=0, nullable=False)

    # Relationships
    user = relationship("User", backref="revision_sessions")
