from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_, func
from typing import Optional, List
import logging
from datetime import datetime

from app.services.mcq_service import MCQService
from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.mcq import MCQQuestion, MCQAttempt, MCQPerformance
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic Models
class MCQOption(BaseModel):
    option_a: str
    option_b: str
    option_c: str
    option_d: str


class MCQQuestionResponse(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    difficulty: str
    topic_tag: str
    eliminator_hint: Optional[str]

    class Config:
        from_attributes = True


class MCQGenerateRequest(BaseModel):
    topic: str
    difficulty: str = "medium"
    count: int = 10
    subject: str = "Prelims"


class MCQGenerateResponse(BaseModel):
    questions: List[MCQQuestionResponse]
    count: int


class MCQSubmitRequest(BaseModel):
    question_id: int
    selected_option: str  # A/B/C/D
    time_taken_seconds: Optional[int] = None
    used_eliminator: bool = False
    was_flagged: bool = False


class MCQAttemptResponse(BaseModel):
    id: int
    is_correct: bool
    marks_obtained: float
    correct_option: str
    explanation: str

    class Config:
        from_attributes = True


class MCQPerformanceResponse(BaseModel):
    total_attempted: int
    correct_count: int
    accuracy_percentage: float
    total_marks_obtained: float
    easy_accuracy: float
    medium_accuracy: float
    hard_accuracy: float
    weak_areas: List[str]

    class Config:
        from_attributes = True


@router.post("/generate", response_model=MCQGenerateResponse)
async def generate_mcqs(
    request: MCQGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate adaptive MCQ set for a topic.
    
    Generates MCQs using LLM, prioritizing weak areas from user's performance.
    Returns questions without correct answers for attempt.
    """
    try:
        logger.info(f"User {current_user.id}: Generating {request.count} MCQs on {request.topic}")
        
        # Fetch weak areas from performance
        performance_stmt = select(MCQPerformance).where(
            MCQPerformance.user_id == current_user.id
        )
        perf_result = await db.execute(performance_stmt)
        performance = perf_result.scalar_one_or_none()
        
        weak_topics = []
        if performance and performance.weak_areas:
            weak_topics = performance.weak_areas[:3]
        
        # Generate MCQs via service
        generated_mcqs = await MCQService.generate_mcq_set(
            topic=request.topic,
            difficulty=request.difficulty,
            count=request.count,
            user_id=current_user.id
        )
        
        if not generated_mcqs:
            raise HTTPException(status_code=500, detail="Failed to generate MCQs")
        
        # Store in database
        questions_to_store = []
        for mcq_data in generated_mcqs:
            question = MCQQuestion(
                question_text=mcq_data.get("question", ""),
                option_a=mcq_data.get("option_a", ""),
                option_b=mcq_data.get("option_b", ""),
                option_c=mcq_data.get("option_c", ""),
                option_d=mcq_data.get("option_d", ""),
                correct_option=mcq_data.get("correct_option", "A"),
                explanation=mcq_data.get("explanation", ""),
                eliminator_hint=mcq_data.get("eliminator_hint"),
                difficulty=mcq_data.get("difficulty", request.difficulty),
                topic_tag=request.topic,
                subject=request.subject
            )
            questions_to_store.append(question)
        
        db.add_all(questions_to_store)
        await db.commit()
        
        # Refresh to get IDs
        for q in questions_to_store:
            await db.refresh(q)
        
        logger.info(f"Stored {len(questions_to_store)} MCQs in database")
        
        # Return without correct answers
        response_questions = [
            MCQQuestionResponse(
                id=q.id,
                question_text=q.question_text,
                option_a=q.option_a,
                option_b=q.option_b,
                option_c=q.option_c,
                option_d=q.option_d,
                difficulty=q.difficulty,
                topic_tag=q.topic_tag,
                eliminator_hint=q.eliminator_hint
            )
            for q in questions_to_store
        ]
        
        return MCQGenerateResponse(
            questions=response_questions,
            count=len(response_questions)
        )
    
    except Exception as e:
        logger.error(f"Error generating MCQs: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{question_id}", response_model=MCQQuestionResponse)
async def get_mcq(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch a specific MCQ question (without correct answer).
    """
    try:
        stmt = select(MCQQuestion).where(MCQQuestion.id == question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        return MCQQuestionResponse(
            id=question.id,
            question_text=question.question_text,
            option_a=question.option_a,
            option_b=question.option_b,
            option_c=question.option_c,
            option_d=question.option_d,
            difficulty=question.difficulty,
            topic_tag=question.topic_tag,
            eliminator_hint=question.eliminator_hint
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching MCQ: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/submit", response_model=MCQAttemptResponse)
async def submit_mcq(
    request: MCQSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit MCQ answer and receive evaluation.
    
    Scoring: +2 for correct, -0.67 for wrong, 0 for skipped
    Updates user performance metrics.
    """
    try:
        logger.info(f"User {current_user.id}: Submitting MCQ {request.question_id}")
        
        # Fetch question
        stmt = select(MCQQuestion).where(MCQQuestion.id == request.question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Evaluate answer
        is_correct = request.selected_option == question.correct_option
        
        if request.selected_option == "":
            marks = 0.0  # Skipped
        elif is_correct:
            marks = 2.0
        else:
            marks = -0.67
        
        # Record attempt
        attempt = MCQAttempt(
            user_id=current_user.id,
            question_id=request.question_id,
            selected_option=request.selected_option,
            is_correct=is_correct,
            marks_obtained=marks,
            time_taken_seconds=request.time_taken_seconds,
            used_eliminator=request.used_eliminator,
            was_flagged=request.was_flagged
        )
        
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        
        # Update performance metrics
        await _update_performance_metrics(current_user.id, db)
        
        logger.info(f"MCQ attempt recorded: correct={is_correct}, marks={marks}")
        
        return MCQAttemptResponse(
            id=attempt.id,
            is_correct=is_correct,
            marks_obtained=marks,
            correct_option=question.correct_option,
            explanation=question.explanation
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting MCQ: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/stats", response_model=MCQPerformanceResponse)
async def get_performance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's MCQ performance analytics.
    
    Returns accuracy by difficulty, weak topics, and overall stats.
    """
    try:
        logger.info(f"Fetching MCQ performance for user {current_user.id}")
        
        # Get or create performance record
        stmt = select(MCQPerformance).where(
            MCQPerformance.user_id == current_user.id
        )
        result = await db.execute(stmt)
        performance = result.scalar_one_or_none()
        
        if not performance:
            # Create new performance record
            performance = MCQPerformance(
                user_id=current_user.id,
                total_attempted=0,
                correct_count=0,
                accuracy_percentage=0.0,
                total_marks_obtained=0.0,
                easy_accuracy=0.0,
                medium_accuracy=0.0,
                hard_accuracy=0.0,
                weak_areas=[]
            )
            db.add(performance)
            await db.commit()
            await db.refresh(performance)
        
        return MCQPerformanceResponse(
            total_attempted=performance.total_attempted,
            correct_count=performance.correct_count,
            accuracy_percentage=performance.accuracy_percentage,
            total_marks_obtained=performance.total_marks_obtained,
            easy_accuracy=performance.easy_accuracy,
            medium_accuracy=performance.medium_accuracy,
            hard_accuracy=performance.hard_accuracy,
            weak_areas=performance.weak_areas or []
        )
    
    except Exception as e:
        logger.error(f"Error fetching performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _update_performance_metrics(user_id: int, db: AsyncSession):
    """
    Recalculate MCQ performance metrics after each attempt.
    """
    try:
        # Get all attempts
        stmt = select(MCQAttempt).where(MCQAttempt.user_id == user_id)
        result = await db.execute(stmt)
        attempts = result.scalars().all()
        
        if not attempts:
            return
        
        # Calculate overall stats
        total = len(attempts)
        correct = sum(1 for a in attempts if a.is_correct)
        accuracy = (correct / total * 100) if total > 0 else 0
        total_marks = sum(a.marks_obtained for a in attempts)
        
        # Get or create performance record
        perf_stmt = select(MCQPerformance).where(
            MCQPerformance.user_id == user_id
        )
        perf_result = await db.execute(perf_stmt)
        performance = perf_result.scalar_one_or_none()
        
        if not performance:
            performance = MCQPerformance(user_id=user_id)
            db.add(performance)
        
        performance.total_attempted = total
        performance.correct_count = correct
        performance.accuracy_percentage = accuracy
        performance.total_marks_obtained = total_marks
        
        # Calculate by difficulty
        easy_attempts = [a for a in attempts if a.question and a.question.difficulty == "easy"]
        medium_attempts = [a for a in attempts if a.question and a.question.difficulty == "medium"]
        hard_attempts = [a for a in attempts if a.question and a.question.difficulty == "hard"]
        
        performance.easy_accuracy = (sum(1 for a in easy_attempts if a.is_correct) / len(easy_attempts) * 100) if easy_attempts else 0.0
        performance.medium_accuracy = (sum(1 for a in medium_attempts if a.is_correct) / len(medium_attempts) * 100) if medium_attempts else 0.0
        performance.hard_accuracy = (sum(1 for a in hard_attempts if a.is_correct) / len(hard_attempts) * 100) if hard_attempts else 0.0
        
        # Identify weak areas
        topic_stats = {}
        for attempt in attempts:
            if attempt.question:
                topic = attempt.question.topic_tag
                if topic not in topic_stats:
                    topic_stats[topic] = {"correct": 0, "total": 0}
                topic_stats[topic]["total"] += 1
                if attempt.is_correct:
                    topic_stats[topic]["correct"] += 1
        
        weak_areas = []
        for topic, stats in topic_stats.items():
            topic_accuracy = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
            if topic_accuracy < 50:
                weak_areas.append(topic)
        
        performance.weak_areas = weak_areas
        performance.updated_at = datetime.utcnow()
        
        await db.commit()
        logger.info(f"Updated MCQ performance for user {user_id}: {accuracy:.1f}% accuracy")
    
    except Exception as e:
        logger.error(f"Error updating performance metrics: {e}")
        await db.rollback()
        raise
