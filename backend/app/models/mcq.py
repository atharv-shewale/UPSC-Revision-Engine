from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base


class MCQQuestion(Base):
    __tablename__ = "mcq_question"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=False)
    option_d = Column(Text, nullable=False)
    correct_option = Column(String, nullable=False)  # A/B/C/D
    explanation = Column(Text, nullable=False)
    eliminator_hint = Column(Text, nullable=True)
    
    # Categorization
    difficulty = Column(String, nullable=False)  # easy/medium/hard
    topic_tag = Column(String, nullable=False, index=True)
    subject = Column(String, nullable=False, index=True)  # GS1/GS2/GS3/GS4/Prelims
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user_attempts = relationship("MCQAttempt", back_populates="question", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MCQQuestion(id={self.id}, topic={self.topic_tag}, difficulty={self.difficulty})>"


class MCQAttempt(Base):
    __tablename__ = "mcq_attempt"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("mcq_question.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Answer tracking
    selected_option = Column(String, nullable=False)  # A/B/C/D or blank if not attempted
    is_correct = Column(Boolean, nullable=False, default=False)
    time_taken_seconds = Column(Integer, nullable=True)
    marks_obtained = Column(Float, nullable=False, default=0.0)  # 2 for correct, -0.67 for wrong, 0 for skipped
    
    # Attempt flags
    used_eliminator = Column(Boolean, nullable=False, default=False)
    was_flagged = Column(Boolean, nullable=False, default=False)
    
    # Metadata
    attempted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", backref="mcq_attempts")
    question = relationship("MCQQuestion", back_populates="user_attempts")

    def __repr__(self):
        return f"<MCQAttempt(id={self.id}, user={self.user_id}, correct={self.is_correct})>"


class MCQPerformance(Base):
    __tablename__ = "mcq_performance"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    
    # Aggregated stats
    total_attempted = Column(Integer, default=0, nullable=False)
    correct_count = Column(Integer, default=0, nullable=False)
    accuracy_percentage = Column(Float, default=0.0, nullable=False)
    total_marks_obtained = Column(Float, default=0.0, nullable=False)
    
    # Performance by subject
    subject_performance = Column(JSON, nullable=True)  # {GS1: {correct: int, total: int, accuracy: float}, ...}
    topic_performance = Column(JSON, nullable=True)  # {topic: {correct: int, total: int, accuracy: float}, ...}
    
    # Difficulty breakdown
    easy_accuracy = Column(Float, default=0.0, nullable=False)
    medium_accuracy = Column(Float, default=0.0, nullable=False)
    hard_accuracy = Column(Float, default=0.0, nullable=False)
    
    # Weak areas (topics where accuracy < 50%)
    weak_areas = Column(ARRAY(String), default=list, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="mcq_performance")

    def __repr__(self):
        return f"<MCQPerformance(user_id={self.user_id}, accuracy={self.accuracy_percentage}%)>"
