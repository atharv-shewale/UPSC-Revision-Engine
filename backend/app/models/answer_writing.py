from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, ARRAY, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base


class AnswerWritingQuestion(Base):
    __tablename__ = "answer_writing_question"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    marks = Column(Integer, nullable=False, default=15)
    time_limit_minutes = Column(Integer, nullable=False, default=15)
    difficulty = Column(String, nullable=False)  # easy/medium/hard
    year = Column(Integer, nullable=True, index=True)
    paper = Column(String, nullable=False, index=True)  # GS1/GS2/GS3/GS4
    topic_tags = Column(ARRAY(String), default=list, nullable=False)
    syllabus_references = Column(ARRAY(String), default=list, nullable=False)
    
    # Model answer components
    model_intro_points = Column(ARRAY(String), default=list, nullable=True)
    model_body_structure = Column(Text, nullable=True)
    model_conclusion = Column(Text, nullable=True)
    key_dimensions = Column(ARRAY(String), default=list, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user_answers = relationship("AnswerWritingAttempt", back_populates="question", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<AnswerWritingQuestion(id={self.id}, marks={self.marks}, paper={self.paper})>"


class AnswerWritingAttempt(Base):
    __tablename__ = "answer_writing_attempt"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("answer_writing_question.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Answer content
    user_answer = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False, default=0)
    
    # Evaluation results
    ai_score = Column(Float, nullable=True)  # 0-marks
    band = Column(String, nullable=True)  # Excellent/Good/Average/Poor/Very Poor
    evaluation_metadata = Column(JSON, nullable=True)  # Store detailed AI evaluation
    
    # Sub-scores
    intro_score = Column(Float, nullable=True)
    body_score = Column(Float, nullable=True)
    conclusion_score = Column(Float, nullable=True)
    language_score = Column(Float, nullable=True)
    
    # Evaluator feedback
    examiner_comments = Column(Text, nullable=True)
    missing_dimensions = Column(ARRAY(String), default=list, nullable=True)
    suggested_keywords = Column(ARRAY(String), default=list, nullable=True)
    improvement_suggestions = Column(ARRAY(String), default=list, nullable=True)
    
    # Flag for drafts vs final submissions
    is_draft = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    evaluated_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", backref="answer_writing_attempts")
    question = relationship("AnswerWritingQuestion", back_populates="user_answers")

    def __repr__(self):
        return f"<AnswerWritingAttempt(id={self.id}, user_id={self.user_id}, score={self.ai_score})>"


class AnswerWritingPerformance(Base):
    __tablename__ = "answer_writing_performance"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    
    # Aggregated stats
    total_attempted = Column(Integer, default=0, nullable=False)
    total_marks_obtained = Column(Float, default=0.0, nullable=False)
    average_score = Column(Float, default=0.0, nullable=False)
    average_band = Column(String, nullable=True)
    
    # Performance by paper
    paper_performance = Column(JSON, nullable=True)  # {GS1: {avg_score: float, attempts: int}, ...}
    
    # Weakness tracking
    weak_dimensions = Column(ARRAY(String), default=list, nullable=False)  # Dimensions scoring < 3/5
    common_mistakes = Column(ARRAY(String), default=list, nullable=False)
    improvement_areas = Column(ARRAY(String), default=list, nullable=False)
    
    # Overall metrics
    average_word_count = Column(Integer, default=0, nullable=False)
    average_time_taken_minutes = Column(Integer, default=0, nullable=False)
    total_time_spent_minutes = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="answer_writing_performance")

    def __repr__(self):
        return f"<AnswerWritingPerformance(user_id={self.user_id}, avg_score={self.average_score})>"
