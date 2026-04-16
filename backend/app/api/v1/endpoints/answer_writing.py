from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from typing import Optional, List
import logging
from datetime import datetime

from app.services.answer_coach import AnswerCoachService
from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.answer_writing import AnswerWritingQuestion, AnswerWritingAttempt, AnswerWritingPerformance
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic Models
class AnswerWritingQuestionResponse(BaseModel):
    id: int
    question_text: str
    marks: int
    time_limit_minutes: int
    difficulty: str
    paper: str
    topic_tags: List[str]
    syllabus_references: List[str]

    class Config:
        from_attributes = True


class AnswerWritingTemplateResponse(BaseModel):
    id: int
    question_text: str
    marks: int
    model_intro_points: Optional[List[str]]
    model_body_structure: Optional[str]
    model_conclusion: Optional[str]
    key_dimensions: Optional[List[str]]

    class Config:
        from_attributes = True


class AnswerWritingSaveDraftRequest(BaseModel):
    question_id: int
    user_answer: str
    time_spent_seconds: Optional[int] = None


class AnswerWritingEvaluateRequest(BaseModel):
    question_id: int
    user_answer: str
    marks: Optional[int] = None


class AnswerWritingEvaluationResponse(BaseModel):
    id: int
    ai_score: float
    band: str
    intro_score: Optional[float]
    body_score: Optional[float]
    conclusion_score: Optional[float]
    language_score: Optional[float]
    examiner_comments: Optional[str]
    missing_dimensions: List[str]
    suggested_keywords: List[str]
    improvement_suggestions: List[str]

    class Config:
        from_attributes = True


class AnswerWritingPerformanceResponse(BaseModel):
    total_attempted: int
    total_marks_obtained: float
    average_score: float
    average_band: Optional[str]
    weak_dimensions: List[str]
    common_mistakes: List[str]
    improvement_areas: List[str]

    class Config:
        from_attributes = True


@router.get("/questions", response_model=List[AnswerWritingQuestionResponse])
async def get_all_questions(
    paper: Optional[str] = None,
    difficulty: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all available answer writing questions, optionally filtered by paper/difficulty.
    """
    try:
        filters = []
        if paper:
            filters.append(AnswerWritingQuestion.paper == paper)
        if difficulty:
            filters.append(AnswerWritingQuestion.difficulty == difficulty)
        
        stmt = select(AnswerWritingQuestion)
        if filters:
            stmt = stmt.where(and_(*filters))
        
        result = await db.execute(stmt)
        questions = result.scalars().all()
        
        return [
            AnswerWritingQuestionResponse(
                id=q.id,
                question_text=q.question_text,
                marks=q.marks,
                time_limit_minutes=q.time_limit_minutes,
                difficulty=q.difficulty,
                paper=q.paper,
                topic_tags=q.topic_tags or [],
                syllabus_references=q.syllabus_references or []
            )
            for q in questions
        ]
    except Exception as e:
        logger.error(f"Error fetching questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/questions/{question_id}/template", response_model=AnswerWritingTemplateResponse)
async def get_question_template(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get answer template for a specific question with model outline.
    """
    try:
        stmt = select(AnswerWritingQuestion).where(AnswerWritingQuestion.id == question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        return AnswerWritingTemplateResponse(
            id=question.id,
            question_text=question.question_text,
            marks=question.marks,
            model_intro_points=question.model_intro_points or [],
            model_body_structure=question.model_body_structure,
            model_conclusion=question.model_conclusion,
            key_dimensions=question.key_dimensions or []
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching template: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/save-draft")
async def save_draft(
    request: AnswerWritingSaveDraftRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Save draft answer without evaluation.
    """
    try:
        logger.info(f"User {current_user.id}: Saving draft for question {request.question_id}")
        
        # Verify question exists
        stmt = select(AnswerWritingQuestion).where(AnswerWritingQuestion.id == request.question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Count existing attempts for this question by user
        count_stmt = select(AnswerWritingAttempt).where(
            and_(
                AnswerWritingAttempt.user_id == current_user.id,
                AnswerWritingAttempt.question_id == request.question_id,
                AnswerWritingAttempt.is_draft == True
            )
        )
        count_result = await db.execute(count_stmt)
        existing_draft = count_result.scalar_one_or_none()
        
        # Update existing draft or create new one
        if existing_draft:
            existing_draft.user_answer = request.user_answer
            existing_draft.word_count = len(request.user_answer.split())
            attempt = existing_draft
        else:
            attempt = AnswerWritingAttempt(
                user_id=current_user.id,
                question_id=request.question_id,
                user_answer=request.user_answer,
                word_count=len(request.user_answer.split()),
                is_draft=True
            )
            db.add(attempt)
        
        await db.commit()
        await db.refresh(attempt)
        
        logger.info(f"Draft saved: attempt_id={attempt.id}, words={attempt.word_count}")
        
        return {"message": "Draft saved successfully", "attempt_id": attempt.id}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving draft: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate", response_model=AnswerWritingEvaluationResponse)
async def evaluate_answer(
    request: AnswerWritingEvaluateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit answer for AI evaluation by an examiner.
    
    Performs comprehensive evaluation:
    - Introduction quality, body structure, conclusion
    - Dimension coverage (social, economic, political, etc.)
    - Keyword usage and current affairs linkage
    - Returns detailed feedback and improvement suggestions
    """
    try:
        logger.info(f"User {current_user.id}: Evaluating answer for question {request.question_id}")
        
        # Fetch question
        stmt = select(AnswerWritingQuestion).where(AnswerWritingQuestion.id == request.question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Use provided marks or question's default
        marks = request.marks or question.marks
        
        # Evaluate via AI service
        evaluation = await AnswerCoachService.evaluate_mains_answer(
            question=question.question_text,
            answer=request.user_answer,
            marks=marks
        )
        
        # Create attempt record
        attempt = AnswerWritingAttempt(
            user_id=current_user.id,
            question_id=request.question_id,
            user_answer=request.user_answer,
            word_count=len(request.user_answer.split()),
            ai_score=evaluation.get("total_score", 0),
            band=evaluation.get("band", "Unknown"),
            evaluation_metadata=evaluation,
            intro_score=evaluation.get("introduction_quality", {}).get("score"),
            body_score=evaluation.get("body_structure", {}).get("score"),
            conclusion_score=evaluation.get("conclusion_quality", {}).get("score"),
            language_score=evaluation.get("word_economy_score", 0),
            examiner_comments=evaluation.get("examiner_comments"),
            missing_dimensions=evaluation.get("body_structure", {}).get("missing_dimensions", []),
            suggested_keywords=evaluation.get("keyword_usage", {}).get("missing", []),
            improvement_suggestions=evaluation.get("improvement_suggestions", []) if "improvement_suggestions" in evaluation else _generate_suggestions(evaluation),
            is_draft=False,
            submitted_at=datetime.utcnow(),
            evaluated_at=datetime.utcnow()
        )
        
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        
        # Update performance metrics in background
        background_tasks.add_task(_update_performance_metrics, current_user.id, db)
        
        logger.info(f"Answer evaluated: attempt_id={attempt.id}, score={attempt.ai_score}, band={attempt.band}")
        
        return AnswerWritingEvaluationResponse(
            id=attempt.id,
            ai_score=attempt.ai_score,
            band=attempt.band,
            intro_score=attempt.intro_score,
            body_score=attempt.body_score,
            conclusion_score=attempt.conclusion_score,
            language_score=attempt.language_score,
            examiner_comments=attempt.examiner_comments,
            missing_dimensions=attempt.missing_dimensions or [],
            suggested_keywords=attempt.suggested_keywords or [],
            improvement_suggestions=attempt.improvement_suggestions or []
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating answer: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance", response_model=AnswerWritingPerformanceResponse)
async def get_performance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's answer writing performance analytics.
    """
    try:
        logger.info(f"Fetching Answer Writing performance for user {current_user.id}")
        
        # Get or create performance record
        stmt = select(AnswerWritingPerformance).where(
            AnswerWritingPerformance.user_id == current_user.id
        )
        result = await db.execute(stmt)
        performance = result.scalar_one_or_none()
        
        if not performance:
            # Create new performance record
            performance = AnswerWritingPerformance(
                user_id=current_user.id,
                total_attempted=0,
                total_marks_obtained=0.0,
                average_score=0.0,
                weak_dimensions=[],
                common_mistakes=[],
                improvement_areas=[]
            )
            db.add(performance)
            await db.commit()
            await db.refresh(performance)
        
        return AnswerWritingPerformanceResponse(
            total_attempted=performance.total_attempted,
            total_marks_obtained=performance.total_marks_obtained,
            average_score=performance.average_score,
            average_band=performance.average_band,
            weak_dimensions=performance.weak_dimensions or [],
            common_mistakes=performance.common_mistakes or [],
            improvement_areas=performance.improvement_areas or []
        )
    
    except Exception as e:
        logger.error(f"Error fetching performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _generate_suggestions(evaluation: dict) -> List[str]:
    """Generate improvement suggestions from evaluation data."""
    suggestions = []
    
    # Add suggestions based on body score
    if evaluation.get("body_structure", {}).get("score", 0) < 3:
        suggestions.append("Improve structure with clear topic sentences and transitions")
    
    # Add suggestions based on language
    word_economy = evaluation.get("word_economy", "")
    if word_economy == "too_verbose":
        suggestions.append("Be more concise - remove unnecessary elaboration")
    elif word_economy == "too_short":
        suggestions.append("Provide more details and examples to strengthen arguments")
    
    # Add suggestions for missing dimensions
    missing_dims = evaluation.get("body_structure", {}).get("missing_dimensions", [])
    if missing_dims:
        suggestions.append(f"Address missing dimensions: {', '.join(missing_dims)}")
    
    # Add general suggestions if none generated
    if not suggestions:
        suggestions = [
            "Focus on current affairs linkage",
            "Include relevant constitutional provisions",
            "Use specific examples and statistics"
        ]
    
    return suggestions[:3]


async def _update_performance_metrics(user_id: int, db: AsyncSession):
    """
    Recalculate Answer Writing performance metrics.
    """
    try:
        # Get all submitted attempts
        stmt = select(AnswerWritingAttempt).where(
            and_(
                AnswerWritingAttempt.user_id == user_id,
                AnswerWritingAttempt.is_draft == False
            )
        )
        result = await db.execute(stmt)
        attempts = result.scalars().all()
        
        if not attempts:
            return
        
        # Calculate overall stats
        total = len(attempts)
        total_marks = sum(a.ai_score or 0 for a in attempts)
        average_score = total_marks / total if total > 0 else 0
        
        # Get or create performance record
        perf_stmt = select(AnswerWritingPerformance).where(
            AnswerWritingPerformance.user_id == user_id
        )
        perf_result = await db.execute(perf_stmt)
        performance = perf_result.scalar_one_or_none()
        
        if not performance:
            performance = AnswerWritingPerformance(user_id=user_id)
            db.add(performance)
        
        performance.total_attempted = total
        performance.total_marks_obtained = total_marks
        performance.average_score = average_score
        
        # Get band distribution
        bands = [a.band for a in attempts if a.band]
        if bands:
            performance.average_band = max(set(bands), key=bands.count)
        
        # Identify weak dimensions
        weak_dims = {}
        for attempt in attempts:
            if attempt.missing_dimensions:
                for dim in attempt.missing_dimensions:
                    weak_dims[dim] = weak_dims.get(dim, 0) + 1
        
        performance.weak_dimensions = [d for d, count in weak_dims.items() if count >= total * 0.3]
        
        # Extract common mistakes
        common_mistakes = []
        for attempt in attempts:
            if attempt.improvement_suggestions:
                common_mistakes.extend(attempt.improvement_suggestions)
        
        performance.common_mistakes = list(set(common_mistakes))[:5]
        performance.updated_at = datetime.utcnow()
        
        await db.commit()
        logger.info(f"Updated Answer Writing performance for user {user_id}: avg_score={average_score:.1f}")
    
    except Exception as e:
        logger.error(f"Error updating performance metrics: {e}")
        await db.rollback()
