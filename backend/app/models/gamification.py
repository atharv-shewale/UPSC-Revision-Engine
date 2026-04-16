from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from app.db.base_class import Base
from datetime import date

class UserStats(Base):
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Streak tracking
    current_streak = Column(Integer, default=0, nullable=False)
    longest_streak = Column(Integer, default=0, nullable=False)
    last_active_date = Column(Date, nullable=True)
    
    # Experience and leveling
    total_xp = Column(Integer, default=0, nullable=False, index=True)
    level = Column(Integer, default=1, nullable=False)  # L1-L5
    
    # Additional stats
    total_cards_reviewed = Column(Integer, default=0, nullable=False)
    total_mcqs_attempted = Column(Integer, default=0, nullable=False)
    total_pyqs_attempted = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", backref="stats", uselist=False)
    achievements = relationship("Achievement", back_populates="user_stats", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UserStats(user_id={self.user_id}, level={self.level}, xp={self.total_xp})>"


class Achievement(Base):
    __tablename__ = "achievement"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    stats_id = Column(Integer, ForeignKey("user_stats.id", ondelete="CASCADE"), nullable=False)
    
    # Badge/achievement type
    badge_type = Column(String, nullable=False, index=True)
    # Types: FIRST_FLASHCARD, WEEK_STREAK, MCQ_CENTURION, PYQ_MASTER, 
    #        ANSWER_WRITER, TOPIC_CONQUEROR, DAILY_MASTER, PERFECT_RECALL, etc.
    
    # Achievement metadata
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    icon_emoji = Column(String, default="🏆", nullable=False)
    
    # Metadata for tracking achievement criteria
    badge_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    earned_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    # Relationships
    user_stats = relationship("UserStats", back_populates="achievements")

    def __repr__(self):
        return f"<Achievement(user_id={self.user_id}, badge_type={self.badge_type})>"


class DailyXP(Base):
    __tablename__ = "daily_xp"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, default=date.today, nullable=False, index=True)
    
    # XP tracking
    xp_earned = Column(Integer, default=0, nullable=False)
    
    # Breakdown by activity (JSON for flexibility)
    # Structure: {flashcard: int, mcq: int, pyq: int, answer_writing: int, 
    #            daily_plan_bonus: int, streak_bonus: int}
    breakdown = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", backref="daily_xp_logs")

    def __repr__(self):
        return f"<DailyXP(user_id={self.user_id}, date={self.date}, xp={self.xp_earned})>"
