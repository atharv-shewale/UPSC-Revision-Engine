from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import logging

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.pyq import PYQ
from app.services.pyq_service import pyq_service
from app.services.gamification import gamification_service
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


class PYQResponse(BaseModel):
    id: int
    year: int
    paper: str
    question_text: str
    answer_hint: Optional[str]
    topic_tags: list
    difficulty: int
    times_appeared: int

    class Config:
        from_attributes = True


class PYQAttemptRequest(BaseModel):
    user_answer: str
    marks: int = 15


class PYQTrendsResponse(BaseModel):
    frequency_by_year: dict
    papers_appeared: list
    likely_repeat: bool
    avg_difficulty: float
    total_appearances: int


@router.get("/search", response_model=dict)
async def search_pyqs(
    topic: Optional[str] = Query(None),
    paper: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None),
    difficulty: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Search PYQs with filters.
    """
    try:
        pyqs, total = await pyq_service.search_pyqs(
            db=db,
            topic=topic,
            paper=paper,
            year_from=year_from,
            difficulty=difficulty,
            limit=limit,
            offset=offset
        )
        
        return {
            "items": pyqs,
            "total": total,
            "offset": offset,
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error searching PYQs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=dict)
async def list_pyqs(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all PYQs paginated.
    """
    try:
        pyqs, total = await pyq_service.search_pyqs(
            db=db,
            limit=limit,
            offset=offset
        )
        
        return {
            "items": pyqs,
            "total": total,
            "offset": offset,
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error listing PYQs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{pyq_id}/attempt", response_model=dict)
async def attempt_pyq(
    pyq_id: int,
    request: PYQAttemptRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit answer to a PYQ and get AI evaluation.
    """
    try:
        # Get PYQ
        pyq = await db.get(PYQ, pyq_id)
        if not pyq:
            raise HTTPException(status_code=404, detail="PYQ not found")
        
        # Analyze answer
        evaluation = await pyq_service.analyze_pyq_answer(
            db=db,
            user_id=current_user.id,
            pyq_id=pyq_id,
            question=pyq.question_text,
            user_answer=request.user_answer,
            answer_hint=pyq.answer_hint or "",
            marks=request.marks
        )
        
        # Award XP
        xp_result = await gamification_service.award_xp(
            db=db,
            user_id=current_user.id,
            activity_type="pyq_attempt",
            metadata={"score": evaluation.get("score", 0)}
        )
        
        # Bonus XP if high score
        if evaluation.get("score", 0) > 7:
            bonus = await gamification_service.award_xp(
                db=db,
                user_id=current_user.id,
                activity_type="pyq_high_score"
            )
            xp_result["xp_earned"] += bonus["xp_earned"]
        
        evaluation["xp_earned"] = xp_result["xp_earned"]
        
        # Update streak
        await gamification_service.update_streak(
            db=db,
            user_id=current_user.id,
            activity_occurred=True
        )
        
        return evaluation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error attempting PYQ: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trends/{topic}", response_model=PYQTrendsResponse)
async def get_pyq_trends(
    topic: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get trend analysis for a topic.
    """
    try:
        trends = await pyq_service.get_pyq_trends(db=db, topic=topic)
        return trends
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommended", response_model=List[PYQResponse])
async def get_recommended_pyqs(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get PYQs recommended based on weak areas.
    """
    try:
        pyqs = await pyq_service.get_recommended_pyqs(
            db=db,
            user_id=current_user.id,
            limit=limit
        )
        return pyqs
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/seed")
async def seed_sample_pyqs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Seed sample PYQs (admin only in production).
    """
    try:
        count = await pyq_service.seed_sample_pyqs(db=db)
        return {"message": f"Seeded {count} PYQs"}
    except Exception as e:
        logger.error(f"Error seeding PYQs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
