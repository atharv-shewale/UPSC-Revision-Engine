from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base


class CurrentAffair(Base):
    __tablename__ = "current_affair"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    source = Column(String, nullable=False)  # News outlet
    published_date = Column(DateTime(timezone=True), nullable=False, index=True)
    
    # Categorization
    category = Column(String, nullable=False, index=True)  # Politics, Economy, Environment, Education, etc.
    importance = Column(Integer, default=3, nullable=False)  # 1-5 scale
    
    # UPSC linkage
    syllabus_papers = Column(ARRAY(String), default=list, nullable=False)  # GS1/GS2/GS3/GS4
    linked_topics = Column(ARRAY(String), default=list, nullable=False)
    
    # Content
    keywords = Column(ARRAY(String), default=list, nullable=False)
    key_points = Column(ARRAY(String), default=list, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user_notes = relationship("UserCurrentAffairNote", back_populates="current_affair", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CurrentAffair(id={self.id}, title={self.title}, importance={self.importance})>"


class UserCurrentAffairNote(Base):
    __tablename__ = "user_current_affair_note"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    affair_id = Column(Integer, ForeignKey("current_affair.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Note content
    note_text = Column(Text, nullable=False)
    personal_tags = Column(ARRAY(String), default=list, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="current_affair_notes")
    current_affair = relationship("CurrentAffair", back_populates="user_notes")

    def __repr__(self):
        return f"<UserCurrentAffairNote(id={self.id}, user_id={self.user_id}, affair_id={self.affair_id})>"
