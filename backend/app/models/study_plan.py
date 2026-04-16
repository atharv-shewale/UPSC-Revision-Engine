from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Date, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base
from datetime import date

class StudyPreference(Base):
    __tablename__ = "study_preference"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Exam planning
    exam_date = Column(Date, nullable=True)
    daily_hours = Column(Float, default=4.0, nullable=False)  # Target daily study hours
    target_rank = Column(Integer, nullable=True)
    
    # Strength/weakness profile
    weak_subjects = Column(ARRAY(String), default=list, nullable=False)
    strong_subjects = Column(ARRAY(String), default=list, nullable=False)
    
    # Additional preferences
    preferences_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="study_preference", uselist=False)

    def __repr__(self):
        return f"<StudyPreference(user_id={self.user_id}, exam_date={self.exam_date})>"


class DailyPlan(Base):
    __tablename__ = "daily_plan"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Plan date
    date = Column(Date, default=date.today, nullable=False, index=True)
    
    # Topics and completion
    topics_planned = Column(ARRAY(String), default=list, nullable=False)
    topics_completed = Column(ARRAY(String), default=list, nullable=False)
    
    # Time tracking
    revision_minutes_target = Column(Integer, default=240, nullable=False)  # 4 hours default
    revision_minutes_actual = Column(Integer, default=0, nullable=False)
    
    # Scoring
    score_for_day = Column(Float, nullable=True)  # 0-100
    
    # Plan structure (Morning/Afternoon/Evening blocks)
    plan_structure = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", backref="daily_plans")

    def __repr__(self):
        return f"<DailyPlan(user_id={self.user_id}, date={self.date})>"


class WeakAreaProfile(Base):
    __tablename__ = "weak_area_profile"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Subject and topic identification
    subject = Column(String, nullable=False)  # e.g., "Polity", "Economy", "Geography"
    topic = Column(String, nullable=False, index=True)  # e.g., "Fundamental Rights", "Stock Market"
    
    # Weakness quantification
    weakness_score = Column(Float, default=0.0, nullable=False)  # 0-100, higher = weaker
    
    # Assessment tracking
    last_assessed = Column(DateTime(timezone=True), nullable=True)
    assessment_count = Column(Integer, default=0, nullable=False)
    
    # Performance metadata for detailed analysis
    performance_metadata = Column(JSON, nullable=True)  # Store detailed metrics
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="weak_areas")

    def __repr__(self):
        return f"<WeakAreaProfile(user_id={self.user_id}, subject={self.subject}, topic={self.topic}, weakness={self.weakness_score})>"
