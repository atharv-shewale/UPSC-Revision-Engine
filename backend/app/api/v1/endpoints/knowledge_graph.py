from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import Optional, List
import logging

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.knowledge_graph import KnowledgeTopic, UserTopicProgress
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic Models
class KnowledgeTopicResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    gs_papers: List[str]
    prelims_relevant: bool
    flashcard_count: int
    pyq_count: int
    avg_accuracy: float
    users_studying: int

    class Config:
        from_attributes = True


class KnowledgeTopicDetailResponse(KnowledgeTopicResponse):
    related_topic_ids: List[int]


class UserTopicProgressResponse(BaseModel):
    topic_id: int
    topic_name: str
    status: str
    completion_percentage: float
    flashcards_learned: int
    flashcards_mastered: int
    pyq_attempted: int
    pyq_correct: int
    overall_accuracy: float
    last_studied_at: Optional[str] = None

    class Config:
        from_attributes = True


class TopicNode(BaseModel):
    id: int
    name: str
    category: str
    related_ids: List[int]
    user_progress: Optional[UserTopicProgressResponse] = None


@router.get("", response_model=List[KnowledgeTopicResponse])
async def list_topics(
    category: Optional[str] = None,
    prelims_only: bool = False,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List knowledge topics with optional filtering.
    
    Parameters:
    - category: Filter by category (History/Polity/Economy/Geography/Environment/Science)
    - prelims_only: Show only prelims-relevant topics
    - limit: Number of items to return
    - offset: Pagination offset
    """
    try:
        logger.info(f"Listing knowledge topics for user {current_user.id}")
        
        filters = []
        if category:
            filters.append(KnowledgeTopic.category == category)
        if prelims_only:
            filters.append(KnowledgeTopic.prelims_relevant == True)
        
        stmt = select(KnowledgeTopic).order_by(KnowledgeTopic.category, KnowledgeTopic.name)
        if filters:
            from sqlalchemy import and_
            stmt = stmt.where(and_(*filters))
        
        stmt = stmt.limit(limit).offset(offset)
        result = await db.execute(stmt)
        topics = result.scalars().all()
        
        return [
            KnowledgeTopicResponse(
                id=t.id,
                name=t.name,
                description=t.description,
                category=t.category,
                gs_papers=t.gs_papers or [],
                prelims_relevant=t.prelims_relevant,
                flashcard_count=t.flashcard_count,
                pyq_count=t.pyq_count,
                avg_accuracy=t.avg_accuracy,
                users_studying=t.users_studying
            )
            for t in topics
        ]
    except Exception as e:
        logger.error(f"Error listing topics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{topic_id}", response_model=KnowledgeTopicDetailResponse)
async def get_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a knowledge topic.
    """
    try:
        stmt = select(KnowledgeTopic).where(KnowledgeTopic.id == topic_id)
        result = await db.execute(stmt)
        topic = result.scalar_one_or_none()
        
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        return KnowledgeTopicDetailResponse(
            id=topic.id,
            name=topic.name,
            description=topic.description,
            category=topic.category,
            gs_papers=topic.gs_papers or [],
            prelims_relevant=topic.prelims_relevant,
            related_topic_ids=topic.related_topic_ids or [],
            flashcard_count=topic.flashcard_count,
            pyq_count=topic.pyq_count,
            avg_accuracy=topic.avg_accuracy,
            users_studying=topic.users_studying
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching topic: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{topic_id}/related", response_model=List[KnowledgeTopicResponse])
async def get_related_topics(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get topics related to a specific topic.
    """
    try:
        stmt = select(KnowledgeTopic).where(KnowledgeTopic.id == topic_id)
        result = await db.execute(stmt)
        topic = result.scalar_one_or_none()
        
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        related_ids = topic.related_topic_ids or []
        if not related_ids:
            return []
        
        # Fetch related topics
        related_stmt = select(KnowledgeTopic).where(KnowledgeTopic.id.in_(related_ids))
        related_result = await db.execute(related_stmt)
        related_topics = related_result.scalars().all()
        
        return [
            KnowledgeTopicResponse(
                id=t.id,
                name=t.name,
                description=t.description,
                category=t.category,
                gs_papers=t.gs_papers or [],
                prelims_relevant=t.prelims_relevant,
                flashcard_count=t.flashcard_count,
                pyq_count=t.pyq_count,
                avg_accuracy=t.avg_accuracy,
                users_studying=t.users_studying
            )
            for t in related_topics
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching related topics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{topic_id}/progress", response_model=UserTopicProgressResponse)
async def get_topic_progress(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's learning progress for a specific topic.
    """
    try:
        stmt = select(UserTopicProgress).where(
            and_(
                UserTopicProgress.user_id == current_user.id,
                UserTopicProgress.topic_id == topic_id
            )
        )
        result = await db.execute(stmt)
        progress = result.scalar_one_or_none()
        
        if not progress:
            # Return default progress if not started
            topic_stmt = select(KnowledgeTopic).where(KnowledgeTopic.id == topic_id)
            topic_result = await db.execute(topic_stmt)
            topic = topic_result.scalar_one_or_none()
            
            if not topic:
                raise HTTPException(status_code=404, detail="Topic not found")
            
            return UserTopicProgressResponse(
                topic_id=topic_id,
                topic_name=topic.name,
                status="not_started",
                completion_percentage=0.0,
                flashcards_learned=0,
                flashcards_mastered=0,
                pyq_attempted=0,
                pyq_correct=0,
                overall_accuracy=0.0
            )
        
        # Fetch topic name
        topic_stmt = select(KnowledgeTopic).where(KnowledgeTopic.id == topic_id)
        topic_result = await db.execute(topic_stmt)
        topic = topic_result.scalar_one_or_none()
        
        return UserTopicProgressResponse(
            topic_id=progress.topic_id,
            topic_name=topic.name if topic else "Unknown",
            status=progress.status,
            completion_percentage=progress.completion_percentage,
            flashcards_learned=progress.flashcards_learned,
            flashcards_mastered=progress.flashcards_mastered,
            pyq_attempted=progress.pyq_attempted,
            pyq_correct=progress.pyq_correct,
            overall_accuracy=progress.overall_accuracy,
            last_studied_at=progress.last_studied_at.isoformat() if progress.last_studied_at else None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching topic progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{topic_id}/graph", response_model=TopicNode)
async def get_topic_graph_node(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get topic node for knowledge graph visualization including related topics and user progress.
    """
    try:
        stmt = select(KnowledgeTopic).where(KnowledgeTopic.id == topic_id)
        result = await db.execute(stmt)
        topic = result.scalar_one_or_none()
        
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        # Get user progress
        progress_stmt = select(UserTopicProgress).where(
            and_(
                UserTopicProgress.user_id == current_user.id,
                UserTopicProgress.topic_id == topic_id
            )
        )
        progress_result = await db.execute(progress_stmt)
        progress = progress_result.scalar_one_or_none()
        
        user_progress = None
        if progress:
            user_progress = UserTopicProgressResponse(
                topic_id=progress.topic_id,
                topic_name=topic.name,
                status=progress.status,
                completion_percentage=progress.completion_percentage,
                flashcards_learned=progress.flashcards_learned,
                flashcards_mastered=progress.flashcards_mastered,
                pyq_attempted=progress.pyq_attempted,
                pyq_correct=progress.pyq_correct,
                overall_accuracy=progress.overall_accuracy,
                last_studied_at=progress.last_studied_at.isoformat() if progress.last_studied_at else None
            )
        
        return TopicNode(
            id=topic.id,
            name=topic.name,
            category=topic.category,
            related_ids=topic.related_topic_ids or [],
            user_progress=user_progress
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching topic graph node: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user/learning-paths", response_model=List[UserTopicProgressResponse])
async def get_user_learning_paths(
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's topic learning progress across all topics.
    
    Parameters:
    - status: Filter by status (not_started/in_progress/mastered)
    - limit: Number of items to return
    - offset: Pagination offset
    """
    try:
        filters = [UserTopicProgress.user_id == current_user.id]
        if status:
            filters.append(UserTopicProgress.status == status)
        
        stmt = select(UserTopicProgress).where(and_(*filters)).order_by(
            desc(UserTopicProgress.last_studied_at)
        ).limit(limit).offset(offset)
        
        result = await db.execute(stmt)
        progress_list = result.scalars().all()
        
        # Fetch topic names
        topic_ids = [p.topic_id for p in progress_list]
        if not topic_ids:
            return []
        
        topics_stmt = select(KnowledgeTopic).where(KnowledgeTopic.id.in_(topic_ids))
        topics_result = await db.execute(topics_stmt)
        topics_map = {t.id: t.name for t in topics_result.scalars().all()}
        
        return [
            UserTopicProgressResponse(
                topic_id=p.topic_id,
                topic_name=topics_map.get(p.topic_id, "Unknown"),
                status=p.status,
                completion_percentage=p.completion_percentage,
                flashcards_learned=p.flashcards_learned,
                flashcards_mastered=p.flashcards_mastered,
                pyq_attempted=p.pyq_attempted,
                pyq_correct=p.pyq_correct,
                overall_accuracy=p.overall_accuracy,
                last_studied_at=p.last_studied_at.isoformat() if p.last_studied_at else None
            )
            for p in progress_list
        ]
    except Exception as e:
        logger.error(f"Error fetching user learning paths: {e}")
        raise HTTPException(status_code=500, detail=str(e))
