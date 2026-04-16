from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import logging

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.revision import RevisionCard, RevisionSession
from app.services.spaced_repetition import spaced_repetition_service
from app.services.gamification import gamification_service
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


class RevisionCardCreate(BaseModel):
    topic: str
    front: str
    back: str
    card_type: str = "concept"


class RevisionCardUpdate(BaseModel):
    quality: int  # 0-5


class RevisionCardResponse(BaseModel):
    id: int
    topic: str
    front: str
    back: str
    card_type: str
    ease_factor: float
    interval_days: int
    repetitions: int
    due_date: str
    last_reviewed: Optional[str]

    class Config:
        from_attributes = True


class GenerateCardsRequest(BaseModel):
    topic: str
    context: str
    resource_id: Optional[int] = None


class StatsResponse(BaseModel):
    total_cards: int
    cards_due_today: int
    cards_reviewed_today: int
    mastery_pct: float
    total_sessions: int


@router.post("/cards/generate", response_model=List[RevisionCardResponse])
async def generate_cards_from_context(
    request: GenerateCardsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Auto-generate flashcards from RAG context using LLM.
    """
    try:
        logger.info(f"Generating cards for user {current_user.id}, topic={request.topic}")
        
        cards = await spaced_repetition_service.auto_generate_cards_from_rag(
            db=db,
            user_id=current_user.id,
            topic=request.topic,
            rag_context=request.context,
            source_resource_id=request.resource_id
        )
        
        # Award XP
        await gamification_service.award_xp(
            db=db,
            user_id=current_user.id,
            activity_type="create_first_card"
        )
        
        return cards
    except Exception as e:
        logger.error(f"Error generating cards: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cards/due", response_model=List[RevisionCardResponse])
async def get_due_cards(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get cards due for review today.
    """
    try:
        cards = await spaced_repetition_service.get_due_cards(
            db=db,
            user_id=current_user.id,
            limit=limit
        )
        return cards
    except Exception as e:
        logger.error(f"Error getting due cards: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cards", response_model=List[RevisionCardResponse])
async def list_all_cards(
    topic: Optional[str] = Query(None),
    card_type: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all user's revision cards with optional filters.
    """
    try:
        cards = await spaced_repetition_service.get_all_cards(
            db=db,
            user_id=current_user.id,
            topic=topic,
            card_type=card_type,
            limit=limit
        )
        return cards
    except Exception as e:
        logger.error(f"Error listing cards: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cards", response_model=RevisionCardResponse)
async def create_card(
    request: RevisionCardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually create a revision card.
    """
    try:
        card = await spaced_repetition_service.manually_create_card(
            db=db,
            user_id=current_user.id,
            topic=request.topic,
            front=request.front,
            back=request.back,
            card_type=request.card_type
        )
        
        # Award XP and check badges
        await gamification_service.award_xp(
            db=db,
            user_id=current_user.id,
            activity_type="create_first_card"
        )
        
        await gamification_service.check_and_award_badges(
            db=db,
            user_id=current_user.id,
            criteria="create_first_card"
        )
        
        return card
    except Exception as e:
        logger.error(f"Error creating card: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cards/{card_id}/review", response_model=dict)
async def review_card(
    card_id: int,
    request: RevisionCardUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Review a card and update SM-2 parameters.
    """
    try:
        if not (0 <= request.quality <= 5):
            raise HTTPException(status_code=400, detail="Quality must be 0-5")
        
        result = await spaced_repetition_service.update_card_review(
            db=db,
            card_id=card_id,
            quality_rating=request.quality,
            user_id=current_user.id
        )
        
        # Award XP based on quality
        xp_result = await gamification_service.award_xp(
            db=db,
            user_id=current_user.id,
            activity_type="flashcard_easy" if request.quality < 3 else "flashcard_hard",
            metadata={"quality_rating": request.quality}
        )
        
        result["xp_earned"] = xp_result["xp_earned"]
        
        # Update streak
        await gamification_service.update_streak(
            db=db,
            user_id=current_user.id,
            activity_occurred=True
        )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reviewing card: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=StatsResponse)
async def get_revision_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's revision statistics.
    """
    try:
        stats = await spaced_repetition_service.get_stats(
            db=db,
            user_id=current_user.id
        )
        return stats
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
