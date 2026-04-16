import logging
import json
from typing import List, Dict, Optional
from datetime import datetime, date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from app.models.study_plan import DailyPlan, WeakAreaProfile, StudyPreference
from app.models.revision import RevisionCard, RevisionSession
from app.models.pyq import UserPYQAttempt
from app.models.gamification import UserStats, DailyXP
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)


class PlannerService:
    """
    Adaptive Daily Revision Planner using AI and performance analytics.
    """

    @staticmethod
    async def generate_daily_plan(
        db: AsyncSession,
        user_id: int,
        force_regenerate: bool = False
    ) -> Dict:
        """
        Generate or retrieve today's adaptive study plan.
        
        Args:
            db: Database session
            user_id: User ID
            force_regenerate: Force regeneration even if exists
        
        Returns:
            Daily plan dictionary with time blocks
        """
        try:
            today = date.today()
            
            # Check if plan exists for today
            if not force_regenerate:
                result = await db.execute(
                    select(DailyPlan).where(
                        and_(
                            DailyPlan.user_id == user_id,
                            DailyPlan.date == today
                        )
                    )
                )
                existing_plan = result.scalar_one_or_none()
                if existing_plan and existing_plan.plan_structure:
                    logger.info(f"Retrieved existing plan for user {user_id}")
                    return existing_plan.plan_structure
            
            # Gather planning inputs
            weak_areas = await PlannerService.get_weak_areas(db, user_id)
            study_prefs = await PlannerService.get_study_preferences(db, user_id)
            due_cards = await PlannerService.count_due_cards(db, user_id)
            
            days_to_exam = None
            daily_hours = 4.0
            if study_prefs:
                if study_prefs.exam_date:
                    days_to_exam = (study_prefs.exam_date - today).days
                daily_hours = study_prefs.daily_hours
            
            # LLM-powered plan generation
            prompt = f"""Generate a detailed UPSC revision plan for TODAY.

User Profile:
- Days to exam: {days_to_exam if days_to_exam else 'Not set'}
- Daily available hours: {daily_hours}
- Flashcards due today: {due_cards}
- Weak areas (weakness score > 60): {json.dumps(weak_areas)}

Create a structured daily plan in JSON format (RETURN ONLY JSON, no other text):
{{
  "morning": [
    {{"topic": "str", "duration_min": int, "activity": "flashcards|mcq|pyq|reading", "resources": "str"}}
  ],
  "afternoon": [...],
  "evening": [...],
  "daily_goal": "motivational message",
  "total_planned_minutes": int,
  "key_focus": "main area to focus on today"
}}

Constraints:
- Morning: 60-90 min, focus on weak areas
- Afternoon: 90-120 min, mix of revision and practice
- Evening: 60-90 min, light revision or MCQs
- Total should be close to {daily_hours * 60} minutes
- Prioritize due flashcards and weak areas"""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are an expert UPSC planner. Generate daily plans as JSON only."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            # Parse JSON
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                plan_structure = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse plan JSON: {e}")
                plan_structure = {
                    "morning": [{"topic": "Flashcard Review", "duration_min": 60, "activity": "flashcards"}],
                    "afternoon": [{"topic": "MCQ Practice", "duration_min": 90, "activity": "mcq"}],
                    "evening": [{"topic": "Light Revision", "duration_min": 60, "activity": "reading"}],
                    "daily_goal": "Stay consistent with your revision schedule"
                }
            
            # Save to database
            daily_plan = DailyPlan(
                user_id=user_id,
                date=today,
                topics_planned=[],
                revision_minutes_target=int(daily_hours * 60),
                plan_structure=plan_structure
            )
            db.add(daily_plan)
            await db.commit()
            
            logger.info(f"Generated daily plan for user {user_id}")
            return plan_structure
        except Exception as e:
            logger.error(f"Error generating daily plan: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def mark_topic_completed(
        db: AsyncSession,
        user_id: int,
        topic: str
    ) -> Dict:
        """
        Mark a topic as completed for today.
        
        Args:
            db: Database session
            user_id: User ID
            topic: Topic name
        
        Returns:
            Updated plan info
        """
        try:
            today = date.today()
            result = await db.execute(
                select(DailyPlan).where(
                    and_(
                        DailyPlan.user_id == user_id,
                        DailyPlan.date == today
                    )
                )
            )
            plan = result.scalar_one_or_none()
            
            if plan:
                if topic not in plan.topics_completed:
                    plan.topics_completed.append(topic)
                db.add(plan)
                await db.commit()
                logger.info(f"Marked {topic} completed for user {user_id}")
            
            return {"completed": True, "topic": topic}
        except Exception as e:
            logger.error(f"Error marking topic completed: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def get_weak_areas(
        db: AsyncSession,
        user_id: int,
        limit: int = 5
    ) -> List[Dict]:
        """
        Get user's top weak areas.
        
        Args:
            db: Database session
            user_id: User ID
            limit: Number of areas to return
        
        Returns:
            List of weak areas with scores
        """
        try:
            result = await db.execute(
                select(WeakAreaProfile)
                .where(WeakAreaProfile.user_id == user_id)
                .order_by(WeakAreaProfile.weakness_score.desc())
                .limit(limit)
            )
            weak_areas = result.scalars().all()
            
            return [
                {
                    "subject": wa.subject,
                    "topic": wa.topic,
                    "weakness_score": wa.weakness_score
                }
                for wa in weak_areas
            ]
        except Exception as e:
            logger.error(f"Error getting weak areas: {e}")
            return []

    @staticmethod
    async def update_weakness_scores(
        db: AsyncSession,
        user_id: int
    ) -> None:
        """
        Recalculate weakness scores based on recent performance.
        
        Args:
            db: Database session
            user_id: User ID
        """
        try:
            # Get recent revision performance
            revision_result = await db.execute(
                select(RevisionCard)
                .where(
                    and_(
                        RevisionCard.user_id == user_id,
                        RevisionCard.last_reviewed.isnot(None)
                    )
                )
                .order_by(RevisionCard.last_reviewed.desc())
                .limit(100)
            )
            recent_cards = revision_result.scalars().all()
            
            # Calculate weakness by topic (lower ease_factor = weaker)
            topic_weakness = {}
            for card in recent_cards:
                topic = card.topic
                # Weakness score: (1 - ease_factor/max_ease) * 100, inverted
                weakness = max(0, 100 - (card.ease_factor / 5.0 * 100))
                if topic not in topic_weakness:
                    topic_weakness[topic] = []
                topic_weakness[topic].append(weakness)
            
            # Update or create weakness profiles
            for topic, weakness_scores in topic_weakness.items():
                avg_weakness = sum(weakness_scores) / len(weakness_scores)
                
                # Try to find existing profile (rough match by topic name)
                result = await db.execute(
                    select(WeakAreaProfile).where(
                        and_(
                            WeakAreaProfile.user_id == user_id,
                            WeakAreaProfile.topic == topic
                        )
                    )
                )
                profile = result.scalar_one_or_none()
                
                if profile:
                    profile.weakness_score = avg_weakness
                    profile.last_assessed = datetime.utcnow()
                    profile.assessment_count += 1
                else:
                    # Create new profile
                    profile = WeakAreaProfile(
                        user_id=user_id,
                        subject="General",
                        topic=topic,
                        weakness_score=avg_weakness,
                        last_assessed=datetime.utcnow(),
                        assessment_count=1
                    )
                db.add(profile)
            
            await db.commit()
            logger.info(f"Updated weakness scores for user {user_id}")
        except Exception as e:
            logger.error(f"Error updating weakness scores: {e}")
            await db.rollback()

    @staticmethod
    async def get_topic_coverage_map(
        db: AsyncSession,
        user_id: int
    ) -> Dict:
        """
        Get syllabus coverage by topic.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Coverage map with percentages
        """
        try:
            # Get all cards by topic
            result = await db.execute(
                select(RevisionCard)
                .where(RevisionCard.user_id == user_id)
            )
            cards = result.scalars().all()
            
            coverage_map = {}
            for card in cards:
                topic = card.topic
                if topic not in coverage_map:
                    coverage_map[topic] = {
                        "total": 0,
                        "mastered": 0,  # repetitions >= 5
                        "coverage_pct": 0
                    }
                
                coverage_map[topic]["total"] += 1
                if card.repetitions >= 5:
                    coverage_map[topic]["mastered"] += 1
            
            # Calculate percentages
            for topic in coverage_map:
                total = coverage_map[topic]["total"]
                mastered = coverage_map[topic]["mastered"]
                coverage_map[topic]["coverage_pct"] = (mastered / total * 100) if total > 0 else 0
            
            return coverage_map
        except Exception as e:
            logger.error(f"Error getting coverage map: {e}")
            return {}

    @staticmethod
    async def save_study_preferences(
        db: AsyncSession,
        user_id: int,
        exam_date: Optional[date],
        daily_hours: float,
        weak_subjects: List[str],
        strong_subjects: List[str],
        target_rank: Optional[int]
    ) -> Dict:
        """
        Save user's study preferences.
        
        Args:
            db: Database session
            user_id: User ID
            exam_date: Target exam date
            daily_hours: Daily study hours
            weak_subjects: List of weak subjects
            strong_subjects: List of strong subjects
            target_rank: Target rank
        
        Returns:
            Saved preferences
        """
        try:
            result = await db.execute(
                select(StudyPreference).where(StudyPreference.user_id == user_id)
            )
            pref = result.scalar_one_or_none()
            
            if pref:
                pref.exam_date = exam_date
                pref.daily_hours = daily_hours
                pref.weak_subjects = weak_subjects
                pref.strong_subjects = strong_subjects
                pref.target_rank = target_rank
            else:
                pref = StudyPreference(
                    user_id=user_id,
                    exam_date=exam_date,
                    daily_hours=daily_hours,
                    weak_subjects=weak_subjects,
                    strong_subjects=strong_subjects,
                    target_rank=target_rank
                )
            
            db.add(pref)
            await db.commit()
            await db.refresh(pref)
            
            logger.info(f"Saved preferences for user {user_id}")
            return {
                "exam_date": exam_date.isoformat() if exam_date else None,
                "daily_hours": daily_hours,
                "weak_subjects": weak_subjects,
                "strong_subjects": strong_subjects
            }
        except Exception as e:
            logger.error(f"Error saving preferences: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def get_streak_info(
        db: AsyncSession,
        user_id: int
    ) -> Dict:
        """
        Get user's revision streak information.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Streak info
        """
        try:
            # Get user stats
            result = await db.execute(
                select(UserStats).where(UserStats.user_id == user_id)
            )
            stats = result.scalar_one_or_none()
            
            if not stats:
                return {
                    "current_streak": 0,
                    "longest_streak": 0,
                    "last_active": None,
                    "xp_points": 0
                }
            
            return {
                "current_streak": stats.current_streak,
                "longest_streak": stats.longest_streak,
                "last_active": stats.last_active_date.isoformat() if stats.last_active_date else None,
                "xp_points": stats.total_xp,
                "level": stats.level
            }
        except Exception as e:
            logger.error(f"Error getting streak info: {e}")
            raise

    @staticmethod
    async def get_study_preferences(
        db: AsyncSession,
        user_id: int
    ) -> Optional[object]:
        """Get user's study preferences."""
        try:
            result = await db.execute(
                select(StudyPreference).where(StudyPreference.user_id == user_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting preferences: {e}")
            return None

    @staticmethod
    async def count_due_cards(
        db: AsyncSession,
        user_id: int
    ) -> int:
        """Count cards due today."""
        try:
            result = await db.execute(
                select(func.count(RevisionCard.id)).where(
                    and_(
                        RevisionCard.user_id == user_id,
                        RevisionCard.due_date <= datetime.utcnow()
                    )
                )
            )
            return result.scalar() or 0
        except Exception as e:
            logger.error(f"Error counting due cards: {e}")
            return 0


planner_service = PlannerService()
