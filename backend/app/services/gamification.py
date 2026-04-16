import logging
from typing import Dict, List, Optional
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.gamification import UserStats, Achievement, DailyXP
from app.models.user import User

logger = logging.getLogger(__name__)


class GamificationService:
    """
    Gamification engine handling XP awards, streaks, levels, and achievements.
    """

    # XP Awards
    XP_AWARDS = {
        "flashcard_easy": 5,
        "flashcard_hard": 10,
        "flashcard_again": 2,
        "mcq_correct": 10,
        "mcq_wrong": 2,
        "pyq_attempt": 20,
        "pyq_high_score": 10,  # Bonus for score > 7
        "answer_writing": 25,
        "daily_plan_100pct": 50,
        "streak_daily": 15
    }

    # Level thresholds
    LEVEL_THRESHOLDS = [
        (0, 1, "Aspirant"),
        (100, 2, "Scholar"),
        (300, 3, "Expert"),
        (700, 4, "Champion"),
        (1500, 5, "IAS Ready")
    ]

    # Badge definitions
    BADGES = {
        "FIRST_FLASHCARD": {
            "title": "First Step",
            "description": "Created your first flashcard",
            "emoji": "🚀",
            "criteria": "create_first_card"
        },
        "WEEK_STREAK": {
            "title": "Week Warrior",
            "description": "Maintained 7-day revision streak",
            "emoji": "🔥",
            "criteria": "streak_7"
        },
        "MONTH_STREAK": {
            "title": "Month Master",
            "description": "Maintained 30-day revision streak",
            "emoji": "⚡",
            "criteria": "streak_30"
        },
        "MCQ_CENTURION": {
            "title": "Centurion",
            "description": "Completed 100 MCQs",
            "emoji": "💯",
            "criteria": "mcq_100"
        },
        "PYQ_MASTER": {
            "title": "PYQ Master",
            "description": "Attempted 50 PYQs",
            "emoji": "📜",
            "criteria": "pyq_50"
        },
        "ANSWER_WRITER": {
            "title": "Answer Architect",
            "description": "Wrote and evaluated 10 Mains answers",
            "emoji": "✍️",
            "criteria": "answer_10"
        },
        "TOPIC_CONQUEROR": {
            "title": "Topic Conqueror",
            "description": "Mastered a complete topic (5+ reps on all cards)",
            "emoji": "👑",
            "criteria": "master_topic"
        },
        "PERFECT_RECALL": {
            "title": "Perfect Recall",
            "description": "Got 5 perfect recalls in a single session",
            "emoji": "💎",
            "criteria": "perfect_recall_5"
        },
        "DAILY_MASTER": {
            "title": "Daily Master",
            "description": "Completed 100% of daily plan",
            "emoji": "✅",
            "criteria": "daily_100pct"
        }
    }

    @staticmethod
    async def award_xp(
        db: AsyncSession,
        user_id: int,
        activity_type: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Award XP for an activity and check for level-ups.
        
        Args:
            db: Database session
            user_id: User ID
            activity_type: Type of activity (flashcard_easy, mcq_correct, etc.)
            metadata: Optional metadata (quality_rating, score, etc.)
        
        Returns:
            Dict with xp_earned, new_total, level_up status
        """
        try:
            # Get or create stats
            result = await db.execute(
                select(UserStats).where(UserStats.user_id == user_id)
            )
            stats = result.scalar_one_or_none()
            
            if not stats:
                stats = UserStats(user_id=user_id)
                db.add(stats)
                await db.commit()
                await db.refresh(stats)
            
            # Calculate XP
            xp_earned = GamificationService._calculate_xp(activity_type, metadata or {})
            
            # Update stats
            old_level = stats.level
            stats.total_xp += xp_earned
            stats.level = GamificationService._calculate_level(stats.total_xp)
            
            level_up = stats.level > old_level
            
            db.add(stats)
            
            # Log daily XP
            today = date.today()
            daily_result = await db.execute(
                select(DailyXP).where(
                    and_(
                        DailyXP.user_id == user_id,
                        DailyXP.date == today
                    )
                )
            )
            daily_xp = daily_result.scalar_one_or_none()
            
            if daily_xp:
                daily_xp.xp_earned += xp_earned
                if daily_xp.breakdown:
                    daily_xp.breakdown[activity_type] = daily_xp.breakdown.get(activity_type, 0) + xp_earned
                else:
                    daily_xp.breakdown = {activity_type: xp_earned}
            else:
                daily_xp = DailyXP(
                    user_id=user_id,
                    xp_earned=xp_earned,
                    breakdown={activity_type: xp_earned}
                )
                db.add(daily_xp)
            
            await db.commit()
            
            logger.info(f"Awarded {xp_earned} XP to user {user_id}, new total: {stats.total_xp}")
            
            return {
                "xp_earned": xp_earned,
                "new_total": stats.total_xp,
                "level_up": level_up,
                "new_level": stats.level if level_up else None,
                "level_name": GamificationService._get_level_name(stats.level)
            }
        except Exception as e:
            logger.error(f"Error awarding XP: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def update_streak(
        db: AsyncSession,
        user_id: int,
        activity_occurred: bool = True
    ) -> Dict:
        """
        Update user's revision streak.
        
        Args:
            db: Database session
            user_id: User ID
            activity_occurred: Whether user was active today
        
        Returns:
            Streak info
        """
        try:
            result = await db.execute(
                select(UserStats).where(UserStats.user_id == user_id)
            )
            stats = result.scalar_one_or_none()
            
            if not stats:
                stats = UserStats(user_id=user_id)
                db.add(stats)
                await db.commit()
                await db.refresh(stats)
            
            today = date.today()
            yesterday = today - __import__('datetime').timedelta(days=1)
            
            if activity_occurred:
                # Check if streak continues
                if stats.last_active_date == yesterday:
                    # Streak continues
                    stats.current_streak += 1
                elif stats.last_active_date != today:
                    # Streak broken, restart
                    stats.current_streak = 1
                # else: already active today, don't increment again
                
                stats.last_active_date = today
                
                # Update longest streak
                if stats.current_streak > stats.longest_streak:
                    stats.longest_streak = stats.current_streak
            else:
                # No activity today, streak breaks
                if stats.last_active_date == today:
                    # Already counted today, don't break
                    pass
                else:
                    stats.current_streak = 0
            
            db.add(stats)
            await db.commit()
            
            logger.info(f"Updated streak for user {user_id}: {stats.current_streak} days")
            
            return {
                "current_streak": stats.current_streak,
                "longest_streak": stats.longest_streak,
                "last_active": stats.last_active_date
            }
        except Exception as e:
            logger.error(f"Error updating streak: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def check_and_award_badges(
        db: AsyncSession,
        user_id: int,
        criteria: str,
        metadata: Optional[Dict] = None
    ) -> List[str]:
        """
        Check for badge achievements and award new ones.
        
        Args:
            db: Database session
            user_id: User ID
            criteria: Badge criteria met
            metadata: Optional metadata for criteria
        
        Returns:
            List of newly earned badges
        """
        try:
            result = await db.execute(
                select(UserStats).where(UserStats.user_id == user_id)
            )
            stats = result.scalar_one_or_none()
            
            if not stats:
                return []
            
            newly_earned = []
            
            # Check each badge
            for badge_id, badge_info in GamificationService.BADGES.items():
                # Check if already earned
                ach_result = await db.execute(
                    select(Achievement).where(
                        and_(
                            Achievement.user_id == user_id,
                            Achievement.badge_type == badge_id
                        )
                    )
                )
                if ach_result.scalar_one_or_none():
                    continue  # Already earned
                
                # Check if criteria met
                should_award = GamificationService._check_badge_criteria(
                    badge_id, criteria, stats, metadata or {}
                )
                
                if should_award:
                    achievement = Achievement(
                        user_id=user_id,
                        stats_id=stats.id,
                        badge_type=badge_id,
                        title=badge_info["title"],
                        description=badge_info["description"],
                        icon_emoji=badge_info["emoji"]
                    )
                    db.add(achievement)
                    newly_earned.append(badge_id)
                    logger.info(f"Awarded badge {badge_id} to user {user_id}")
            
            if newly_earned:
                await db.commit()
            
            return newly_earned
        except Exception as e:
            logger.error(f"Error checking badges: {e}")
            await db.rollback()
            return []

    @staticmethod
    def _calculate_xp(activity_type: str, metadata: Dict) -> int:
        """Calculate XP based on activity and quality."""
        base_xp = GamificationService.XP_AWARDS.get(activity_type, 0)
        
        # Apply multipliers
        if "quality_rating" in metadata:
            # Spaced repetition quality
            quality = metadata["quality_rating"]
            if quality < 3:
                return 2
            elif quality == 3:
                return base_xp
            else:
                return int(base_xp * (quality / 3))
        
        if "score" in metadata and "marks" in metadata:
            # Mains evaluation
            score_pct = metadata["score"] / metadata["marks"]
            return int(base_xp * score_pct)
        
        return base_xp

    @staticmethod
    def _calculate_level(total_xp: int) -> int:
        """Calculate level from total XP."""
        for threshold, level, _ in GamificationService.LEVEL_THRESHOLDS:
            if total_xp < threshold:
                return level - 1
        return 5

    @staticmethod
    def _get_level_name(level: int) -> str:
        """Get level name."""
        for threshold, lv, name in GamificationService.LEVEL_THRESHOLDS:
            if lv == level:
                return name
        return "Unknown"

    @staticmethod
    def _check_badge_criteria(badge_id: str, criteria: str, stats, metadata: Dict) -> bool:
        """Check if badge criteria is met."""
        # Simple matching for now - would expand with DB queries
        badge_criteria = GamificationService.BADGES[badge_id]["criteria"]
        
        matches = {
            "create_first_card": criteria == "create_first_card",
            "streak_7": criteria == "streak_7" and stats.current_streak >= 7,
            "streak_30": criteria == "streak_30" and stats.current_streak >= 30,
            "mcq_100": criteria == "mcq_100" and stats.total_mcqs_attempted >= 100,
            "pyq_50": criteria == "pyq_50" and stats.total_pyqs_attempted >= 50,
            "answer_10": criteria == "answer_10" and metadata.get("answer_count", 0) >= 10,
            "master_topic": criteria == "master_topic",
            "perfect_recall_5": criteria == "perfect_recall_5",
            "daily_100pct": criteria == "daily_100pct"
        }
        
        return matches.get(badge_criteria, False)


gamification_service = GamificationService()
