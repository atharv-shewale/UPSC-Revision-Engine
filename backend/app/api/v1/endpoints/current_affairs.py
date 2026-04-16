from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_, func
from typing import Optional, List
import logging
from datetime import datetime, timedelta

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.current_affairs import CurrentAffair, UserCurrentAffairNote
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic Models
class CurrentAffairResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    importance: int
    syllabus_papers: List[str]
    linked_topics: List[str]
    keywords: List[str]
    published_date: str
    source: str

    class Config:
        from_attributes = True


class CurrentAffairDetailResponse(CurrentAffairResponse):
    key_points: List[str]

    class Config:
        from_attributes = True


class UserNoteRequest(BaseModel):
    note_text: str
    personal_tags: Optional[List[str]] = None


class UserNoteResponse(BaseModel):
    id: int
    note_text: str
    personal_tags: List[str]
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[CurrentAffairResponse])
async def list_current_affairs(
    category: Optional[str] = None,
    importance: Optional[int] = None,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List current affairs with optional filtering.
    
    Parameters:
    - category: Filter by category (Politics, Economy, Environment, etc.)
    - importance: Filter by importance (1-5)
    - limit: Number of items to return
    - offset: Pagination offset
    """
    try:
        logger.info(f"Listing current affairs for user {current_user.id}")
        
        filters = []
        if category:
            filters.append(CurrentAffair.category == category)
        if importance:
            filters.append(CurrentAffair.importance == importance)
        
        stmt = select(CurrentAffair).order_by(desc(CurrentAffair.published_date))
        if filters:
            stmt = stmt.where(and_(*filters))
        
        stmt = stmt.limit(limit).offset(offset)
        result = await db.execute(stmt)
        affairs = result.scalars().all()
        
        return [
            CurrentAffairResponse(
                id=a.id,
                title=a.title,
                description=a.description,
                category=a.category,
                importance=a.importance,
                syllabus_papers=a.syllabus_papers or [],
                linked_topics=a.linked_topics or [],
                keywords=a.keywords or [],
                published_date=a.published_date.isoformat(),
                source=a.source
            )
            for a in affairs
        ]
    except Exception as e:
        logger.error(f"Error listing current affairs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{affair_id}", response_model=CurrentAffairDetailResponse)
async def get_current_affair(
    affair_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a specific current affair.
    """
    try:
        stmt = select(CurrentAffair).where(CurrentAffair.id == affair_id)
        result = await db.execute(stmt)
        affair = result.scalar_one_or_none()
        
        if not affair:
            raise HTTPException(status_code=404, detail="Current affair not found")
        
        return CurrentAffairDetailResponse(
            id=affair.id,
            title=affair.title,
            description=affair.description,
            category=affair.category,
            importance=affair.importance,
            syllabus_papers=affair.syllabus_papers or [],
            linked_topics=affair.linked_topics or [],
            keywords=affair.keywords or [],
            key_points=affair.key_points or [],
            published_date=affair.published_date.isoformat(),
            source=affair.source
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching current affair: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{affair_id}/notes", response_model=UserNoteResponse)
async def add_note(
    affair_id: int,
    request: UserNoteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Add a personal note to a current affair.
    """
    try:
        logger.info(f"User {current_user.id}: Adding note to affair {affair_id}")
        
        # Verify affair exists
        affair_stmt = select(CurrentAffair).where(CurrentAffair.id == affair_id)
        affair_result = await db.execute(affair_stmt)
        affair = affair_result.scalar_one_or_none()
        
        if not affair:
            raise HTTPException(status_code=404, detail="Current affair not found")
        
        # Create note
        note = UserCurrentAffairNote(
            user_id=current_user.id,
            affair_id=affair_id,
            note_text=request.note_text,
            personal_tags=request.personal_tags or []
        )
        
        db.add(note)
        await db.commit()
        await db.refresh(note)
        
        logger.info(f"Note created: note_id={note.id}")
        
        return UserNoteResponse(
            id=note.id,
            note_text=note.note_text,
            personal_tags=note.personal_tags or [],
            created_at=note.created_at.isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding note: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{affair_id}/notes", response_model=List[UserNoteResponse])
async def get_notes(
    affair_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all user's notes for a specific current affair.
    """
    try:
        stmt = select(UserCurrentAffairNote).where(
            and_(
                UserCurrentAffairNote.user_id == current_user.id,
                UserCurrentAffairNote.affair_id == affair_id
            )
        )
        result = await db.execute(stmt)
        notes = result.scalars().all()
        
        return [
            UserNoteResponse(
                id=n.id,
                note_text=n.note_text,
                personal_tags=n.personal_tags or [],
                created_at=n.created_at.isoformat()
            )
            for n in notes
        ]
    except Exception as e:
        logger.error(f"Error fetching notes: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{affair_id}/notes/{note_id}")
async def delete_note(
    affair_id: int,
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a user's note.
    """
    try:
        logger.info(f"User {current_user.id}: Deleting note {note_id}")
        
        stmt = select(UserCurrentAffairNote).where(
            and_(
                UserCurrentAffairNote.id == note_id,
                UserCurrentAffairNote.user_id == current_user.id,
                UserCurrentAffairNote.affair_id == affair_id
            )
        )
        result = await db.execute(stmt)
        note = result.scalar_one_or_none()
        
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        
        await db.delete(note)
        await db.commit()
        
        logger.info(f"Note deleted: note_id={note_id}")
        
        return {"message": "Note deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting note: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
