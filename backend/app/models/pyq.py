from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base

class PYQ(Base):
    __tablename__ = "pyq"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False, index=True)
    paper = Column(String, nullable=False, index=True)  # GS1/GS2/GS3/GS4/Prelims
    question_text = Column(Text, nullable=False)
    answer_hint = Column(Text, nullable=True)
    
    # Tagging and difficulty
    topic_tags = Column(ARRAY(String), default=list, nullable=False)
    difficulty = Column(Integer, default=3, nullable=False)  # 1-5 scale
    times_appeared = Column(Integer, default=1, nullable=False)
    
    # Knowledge graph linkage
    linked_syllabus_nodes = Column(ARRAY(String), default=list, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user_attempts = relationship("UserPYQAttempt", back_populates="pyq", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PYQ(id={self.id}, year={self.year}, paper={self.paper})>"


class UserPYQAttempt(Base):
    __tablename__ = "user_pyq_attempt"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    pyq_id = Column(Integer, ForeignKey("pyq.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Answer tracking
    user_answer = Column(Text, nullable=True)
    ai_score = Column(Float, nullable=True)  # 0-10
    ai_feedback = Column(Text, nullable=True)
    
    # Additional evaluation metadata
    evaluation_metadata = Column(JSON, nullable=True)  # Store detailed evaluation results
    
    # Timestamps
    attempted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", backref="pyq_attempts")
    pyq = relationship("PYQ", back_populates="user_attempts")

    def __repr__(self):
        return f"<UserPYQAttempt(id={self.id}, user_id={self.user_id}, pyq_id={self.pyq_id}, score={self.ai_score})>"
