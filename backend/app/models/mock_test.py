from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base


class MockTest(Base):
    __tablename__ = "mock_test"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    
    # Test structure
    test_type = Column(String, nullable=False)  # Full_GS/GS1/GS2/GS3/GS4/Prelims
    total_questions = Column(Integer, default=80, nullable=False)
    total_marks = Column(Integer, default=250, nullable=False)
    duration_minutes = Column(Integer, default=120, nullable=False)
    
    # Difficulty
    difficulty = Column(String, nullable=False)  # easy/medium/hard/mixed
    
    # Question distribution
    questions_per_section = Column(JSON, nullable=True)  # {section_name: count}
    
    # Metadata
    created_by = Column(String, nullable=False)  # admin/system
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=True, index=True)
    is_published = Column(Boolean, default=False, nullable=False)

    # Relationships
    questions = relationship("MockTestQuestion", back_populates="test", cascade="all, delete-orphan")
    user_attempts = relationship("UserMockTestAttempt", back_populates="test", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MockTest(id={self.id}, title={self.title}, type={self.test_type})>"


class MockTestQuestion(Base):
    __tablename__ = "mock_test_question"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("mock_test.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Question content
    question_text = Column(Text, nullable=False)
    question_number = Column(Integer, nullable=False)  # Order in test
    
    # Options (GS papers - descriptive)
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=False)
    option_d = Column(Text, nullable=False)
    
    # Answer
    correct_option = Column(String, nullable=False)  # A/B/C/D
    marks = Column(Integer, default=2, nullable=False)
    
    # Categorization
    section = Column(String, nullable=False, index=True)  # Section within test (e.g., GS1-History)
    difficulty = Column(String, nullable=False)  # easy/medium/hard
    topic_tags = Column(ARRAY(String), default=list, nullable=False)
    
    # Explanation
    explanation = Column(Text, nullable=True)
    reference = Column(String, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    test = relationship("MockTest", back_populates="questions")
    user_answers = relationship("UserMockTestAnswer", back_populates="question", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MockTestQuestion(id={self.id}, test_id={self.test_id}, q_num={self.question_number})>"


class UserMockTestAttempt(Base):
    __tablename__ = "user_mock_test_attempt"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    test_id = Column(Integer, ForeignKey("mock_test.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Attempt tracking
    status = Column(String, default="in_progress", nullable=False)  # in_progress/completed/abandoned
    questions_attempted = Column(Integer, default=0, nullable=False)
    questions_correct = Column(Integer, default=0, nullable=False)
    total_marks_obtained = Column(Float, default=0.0, nullable=False)
    accuracy_percentage = Column(Float, default=0.0, nullable=False)
    
    # Timing
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Performance by section
    section_performance = Column(JSON, nullable=True)  # {section: {correct: int, total: int, accuracy: float}}
    
    # Flag for review
    marked_for_review = Column(Boolean, default=False, nullable=False)

    # Relationships
    user = relationship("User", backref="mock_test_attempts")
    test = relationship("MockTest", back_populates="user_attempts")
    answers = relationship("UserMockTestAnswer", back_populates="attempt", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UserMockTestAttempt(id={self.id}, user={self.user_id}, status={self.status})>"


class UserMockTestAnswer(Base):
    __tablename__ = "user_mock_test_answer"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("user_mock_test_attempt.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("mock_test_question.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Answer
    selected_option = Column(String, nullable=True)  # A/B/C/D or NULL if not attempted
    is_correct = Column(Boolean, nullable=False, default=False)
    marks_obtained = Column(Float, nullable=False, default=0.0)  # 2 for correct, 0 otherwise
    
    # Flags
    was_flagged = Column(Boolean, default=False, nullable=False)
    time_spent_seconds = Column(Integer, nullable=True)
    
    # Timestamps
    answered_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    attempt = relationship("UserMockTestAttempt", back_populates="answers")
    question = relationship("MockTestQuestion", back_populates="user_answers")

    def __repr__(self):
        return f"<UserMockTestAnswer(id={self.id}, correct={self.is_correct})>"
