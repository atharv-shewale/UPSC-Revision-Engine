from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from datetime import date
import logging

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.services.planner_service import planner_service
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


class PreferencesRequest(BaseModel):
    exam_date: Optional[date] = None
    daily_hours: float = 4.0
    weak_subjects: List[str] = []
    strong_subjects: List[str] = []
    target_rank: Optional[int] = None


class DailyPlanResponse(BaseModel):
    morning: list
    afternoon: list
    evening: list
    daily_goal: str
    total_planned_minutes: Optional[int]
    key_focus: Optional[str]


class StreakResponse(BaseModel):
    current_streak: int
    longest_streak: int
    last_active: Optional[str]
    xp_points: int
    level: int


@router.get("/today", response_model=DailyPlanResponse)
async def get_todays_plan(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get or generate today's adaptive study plan.
    """
    try:
        plan = await planner_service.generate_daily_plan(
            db=db,
            user_id=current_user.id
        )
        return plan
    except Exception as e:
        logger.error(f"Error getting daily plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/today/regenerate", response_model=DailyPlanResponse)
async def regenerate_todays_plan(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Force regenerate today's study plan.
    """
    try:
        plan = await planner_service.generate_daily_plan(
            db=db,
            user_id=current_user.id,
            force_regenerate=True
        )
        return plan
    except Exception as e:
        logger.error(f"Error regenerating plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/complete/{topic}", response_model=dict)
async def mark_topic_completed(
    topic: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mark a topic as completed for today.
    """
    try:
        result = await planner_service.mark_topic_completed(
            db=db,
            user_id=current_user.id,
            topic=topic
        )
        return result
    except Exception as e:
        logger.error(f"Error completing topic: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/weak-areas", response_model=list)
async def get_weak_areas(
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's top weak areas.
    """
    try:
        weak_areas = await planner_service.get_weak_areas(
            db=db,
            user_id=current_user.id,
            limit=limit
        )
        return weak_areas
    except Exception as e:
        logger.error(f"Error getting weak areas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/syllabus-map", response_model=dict)
async def get_syllabus_coverage(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get syllabus topic coverage map.
    """
    try:
        coverage_map = await planner_service.get_topic_coverage_map(
            db=db,
            user_id=current_user.id
        )
        return coverage_map
    except Exception as e:
        logger.error(f"Error getting coverage map: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/preferences", response_model=dict)
async def save_preferences(
    request: PreferencesRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Save user's study preferences.
    """
    try:
        result = await planner_service.save_study_preferences(
            db=db,
            user_id=current_user.id,
            exam_date=request.exam_date,
            daily_hours=request.daily_hours,
            weak_subjects=request.weak_subjects,
            strong_subjects=request.strong_subjects,
            target_rank=request.target_rank
        )
        return result
    except Exception as e:
        logger.error(f"Error saving preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/streak", response_model=StreakResponse)
async def get_streak_info(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's streak and gamification info.
    """
    try:
        streak_info = await planner_service.get_streak_info(
            db=db,
            user_id=current_user.id
        )
        return streak_info
    except Exception as e:
        logger.error(f"Error getting streak: {e}")
        raise HTTPException(status_code=500, detail=str(e))
