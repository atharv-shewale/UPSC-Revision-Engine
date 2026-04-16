from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional
import json
import logging

from app.services.rag_service import rag_service
from app.api.v1.schemas import ChatRequest, ChatResponse
from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.resource import Resource
from app.models.conversation import ConversationHistory

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Principal chat endpoint for revision with conversation history.
    
    Takes a query and optionally a specific resource to focus on.
    Validates resource ownership, retrieves context from previous conversations,
    and stores the interaction for history/analytics.
    """
    try:
        # Authorization: If resource_id specified, verify user owns it
        if request.resource_id:
            result = await db.execute(
                select(Resource).where(
                    (Resource.id == request.resource_id) & 
                    (Resource.owner_id == current_user.id)
                )
            )
            resource = result.scalar_one_or_none()
            if not resource:
                raise HTTPException(status_code=403, detail="Access denied. Resource not found or not owned by user.")
        
        # Retrieve last 3 conversations for context
        previous_context = ""
        result = await db.execute(
            select(ConversationHistory)
            .where(ConversationHistory.user_id == current_user.id)
            .order_by(desc(ConversationHistory.created_at))
            .limit(3)
        )
        prev_convos = result.scalars().all()
        
        if prev_convos:
            previous_context = "\n\nRecent conversation history for context:\n"
            for conv in reversed(prev_convos):  # Show in chronological order
                previous_context += f"Q: {conv.query}\nA: {conv.response[:200]}...\n\n"
        
        # Call RAG service with previous context
        rag_response = await rag_service.get_response(
            query=request.query,
            resource_id=request.resource_id,
            previous_context=previous_context
        )
        
        # Store conversation in history
        history = ConversationHistory(
            user_id=current_user.id,
            query=request.query,
            response=rag_response.get("answer", ""),
            sources=json.dumps(rag_response.get("sources", [])),
            related_topics=json.dumps(rag_response.get("related_topics", [])),
            confidence_score=rag_response.get("confidence", None)
        )
        db.add(history)
        await db.commit()
        
        return ChatResponse(
            answer=rag_response.get("answer", ""),
            sources=rag_response.get("sources", []),
            related_topics=rag_response.get("related_topics", []),
            confidence=rag_response.get("confidence", None)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
