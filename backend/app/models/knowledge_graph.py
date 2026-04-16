from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base


class KnowledgeTopic(Base):
    __tablename__ = "knowledge_topic"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True, index=True)
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False, index=True)  # History/Polity/Economy/Geography/Environment/Science
    
    # Syllabus mapping
    gs_papers = Column(ARRAY(String), default=list, nullable=False)  # Which GS papers cover this
    prelims_relevant = Column(Boolean, default=True, nullable=False)
    
    # Related topics (linked in knowledge graph)
    related_topic_ids = Column(ARRAY(Integer), default=list, nullable=False)
    
    # Learning resources
    flashcard_count = Column(Integer, default=0, nullable=False)
    pyq_count = Column(Integer, default=0, nullable=False)
    
    # User statistics (aggregated)
    avg_accuracy = Column(Float, default=0.0, nullable=False)
    users_studying = Column(Integer, default=0, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user_topic_progress = relationship("UserTopicProgress", back_populates="topic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<KnowledgeTopic(id={self.id}, name={self.name}, category={self.category})>"


class UserTopicProgress(Base):
    __tablename__ = "user_topic_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("knowledge_topic.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Progress tracking
    flashcards_learned = Column(Integer, default=0, nullable=False)
    flashcards_mastered = Column(Integer, default=0, nullable=False)
    pyq_attempted = Column(Integer, default=0, nullable=False)
    pyq_correct = Column(Integer, default=0, nullable=False)
    
    # Accuracy
    overall_accuracy = Column(Float, default=0.0, nullable=False)
    last_accuracy = Column(Float, nullable=True)
    
    # Status
    status = Column(String, default="not_started", nullable=False)  # not_started/in_progress/mastered
    completion_percentage = Column(Float, default=0.0, nullable=False)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=True)
    last_studied_at = Column(DateTime(timezone=True), nullable=True)
    mastered_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", backref="topic_progress")
    topic = relationship("KnowledgeTopic", back_populates="user_topic_progress")

    def __repr__(self):
        return f"<UserTopicProgress(user={self.user_id}, topic={self.topic_id}, status={self.status})>"
