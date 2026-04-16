from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import Optional, List
import logging
from datetime import datetime

from app.api.v1.deps import get_current_user, get_db
from app.models.user import User
from app.models.mock_test import MockTest, MockTestQuestion, UserMockTestAttempt, UserMockTestAnswer
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic Models
class MockTestQuestionResponse(BaseModel):
    id: int
    question_number: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    marks: int
    difficulty: str
    topic_tags: List[str]

    class Config:
        from_attributes = True


class MockTestResponse(BaseModel):
    id: int
    title: str
    description: str
    test_type: str
    total_questions: int
    total_marks: int
    duration_minutes: int
    difficulty: str
    is_published: bool

    class Config:
        from_attributes = True


class MockTestDetailResponse(MockTestResponse):
    questions: Optional[List[MockTestQuestionResponse]] = None


class MockTestSubmitRequest(BaseModel):
    answers: List[dict]  # [{question_id: int, selected_option: str}]


class MockTestAnswerResponse(BaseModel):
    question_id: int
    selected_option: Optional[str]
    is_correct: bool
    marks_obtained: float
    correct_option: str
    explanation: Optional[str] = None

    class Config:
        from_attributes = True


class MockTestResultResponse(BaseModel):
    attempt_id: int
    test_id: int
    title: str
    total_marks: int
    marks_obtained: float
    accuracy_percentage: float
    questions_correct: int
    questions_attempted: int
    duration_seconds: int
    answers: List[MockTestAnswerResponse]

    class Config:
        from_attributes = True


@router.get("", response_model=List[MockTestResponse])
async def list_tests(
    test_type: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List available mock tests.
    
    Parameters:
    - test_type: Filter by test type (Full_GS/GS1/GS2/GS3/GS4/Prelims)
    - limit: Number of items to return
    - offset: Pagination offset
    """
    try:
        logger.info(f"Listing mock tests for user {current_user.id}")
        
        stmt = select(MockTest).where(MockTest.is_published == True).order_by(desc(MockTest.published_at))
        
        if test_type:
            stmt = stmt.where(MockTest.test_type == test_type)
        
        stmt = stmt.limit(limit).offset(offset)
        result = await db.execute(stmt)
        tests = result.scalars().all()
        
        return [
            MockTestResponse(
                id=t.id,
                title=t.title,
                description=t.description,
                test_type=t.test_type,
                total_questions=t.total_questions,
                total_marks=t.total_marks,
                duration_minutes=t.duration_minutes,
                difficulty=t.difficulty,
                is_published=t.is_published
            )
            for t in tests
        ]
    except Exception as e:
        logger.error(f"Error listing mock tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{test_id}", response_model=MockTestDetailResponse)
async def get_test(
    test_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a mock test.
    """
    try:
        stmt = select(MockTest).where(MockTest.id == test_id)
        result = await db.execute(stmt)
        test = result.scalar_one_or_none()
        
        if not test:
            raise HTTPException(status_code=404, detail="Mock test not found")
        
        # Get questions without answers
        q_stmt = select(MockTestQuestion).where(
            MockTestQuestion.test_id == test_id
        ).order_by(MockTestQuestion.question_number)
        q_result = await db.execute(q_stmt)
        questions = q_result.scalars().all()
        
        return MockTestDetailResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            test_type=test.test_type,
            total_questions=test.total_questions,
            total_marks=test.total_marks,
            duration_minutes=test.duration_minutes,
            difficulty=test.difficulty,
            is_published=test.is_published,
            questions=[
                MockTestQuestionResponse(
                    id=q.id,
                    question_number=q.question_number,
                    question_text=q.question_text,
                    option_a=q.option_a,
                    option_b=q.option_b,
                    option_c=q.option_c,
                    option_d=q.option_d,
                    marks=q.marks,
                    difficulty=q.difficulty,
                    topic_tags=q.topic_tags or []
                )
                for q in questions
            ]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching mock test: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{test_id}/start")
async def start_test(
    test_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Start a new mock test attempt.
    """
    try:
        logger.info(f"User {current_user.id}: Starting test {test_id}")
        
        # Verify test exists
        stmt = select(MockTest).where(MockTest.id == test_id)
        result = await db.execute(stmt)
        test = result.scalar_one_or_none()
        
        if not test:
            raise HTTPException(status_code=404, detail="Mock test not found")
        
        # Create attempt record
        attempt = UserMockTestAttempt(
            user_id=current_user.id,
            test_id=test_id,
            status="in_progress",
            started_at=datetime.utcnow()
        )
        
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        
        logger.info(f"Test attempt started: attempt_id={attempt.id}")
        
        return {
            "attempt_id": attempt.id,
            "test_id": test_id,
            "started_at": attempt.started_at.isoformat(),
            "duration_minutes": test.duration_minutes
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting test: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{test_id}/submit", response_model=MockTestResultResponse)
async def submit_test(
    test_id: int,
    request: MockTestSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit test answers and get results.
    """
    try:
        logger.info(f"User {current_user.id}: Submitting test {test_id}")
        
        # Get test
        test_stmt = select(MockTest).where(MockTest.id == test_id)
        test_result = await db.execute(test_stmt)
        test = test_result.scalar_one_or_none()
        
        if not test:
            raise HTTPException(status_code=404, detail="Mock test not found")
        
        # Get in-progress attempt
        attempt_stmt = select(UserMockTestAttempt).where(
            and_(
                UserMockTestAttempt.user_id == current_user.id,
                UserMockTestAttempt.test_id == test_id,
                UserMockTestAttempt.status == "in_progress"
            )
        )
        attempt_result = await db.execute(attempt_stmt)
        attempt = attempt_result.scalar_one_or_none()
        
        if not attempt:
            raise HTTPException(status_code=404, detail="Test attempt not found or already submitted")
        
        # Process answers
        total_marks = 0.0
        correct_count = 0
        answer_responses = []
        
        for answer in request.answers:
            question_id = answer.get("question_id")
            selected_option = answer.get("selected_option")
            
            # Get question
            q_stmt = select(MockTestQuestion).where(MockTestQuestion.id == question_id)
            q_result = await db.execute(q_stmt)
            question = q_result.scalar_one_or_none()
            
            if not question:
                continue
            
            # Evaluate
            is_correct = selected_option == question.correct_option if selected_option else False
            marks_obtained = question.marks if is_correct else 0.0
            
            # Record answer
            user_answer = UserMockTestAnswer(
                attempt_id=attempt.id,
                question_id=question_id,
                selected_option=selected_option,
                is_correct=is_correct,
                marks_obtained=marks_obtained,
                time_spent_seconds=0
            )
            db.add(user_answer)
            
            if is_correct:
                correct_count += 1
            total_marks += marks_obtained
            
            answer_responses.append(MockTestAnswerResponse(
                question_id=question_id,
                selected_option=selected_option,
                is_correct=is_correct,
                marks_obtained=marks_obtained,
                correct_option=question.correct_option,
                explanation=question.explanation
            ))
        
        # Calculate metrics
        accuracy = (correct_count / len(request.answers) * 100) if request.answers else 0.0
        duration = (datetime.utcnow() - attempt.started_at).total_seconds() if attempt.started_at else 0
        
        # Update attempt
        attempt.status = "completed"
        attempt.completed_at = datetime.utcnow()
        attempt.questions_attempted = len(request.answers)
        attempt.questions_correct = correct_count
        attempt.total_marks_obtained = total_marks
        attempt.accuracy_percentage = accuracy
        attempt.duration_seconds = int(duration)
        
        await db.commit()
        
        logger.info(f"Test submitted: attempt_id={attempt.id}, marks={total_marks}, accuracy={accuracy}%")
        
        return MockTestResultResponse(
            attempt_id=attempt.id,
            test_id=test_id,
            title=test.title,
            total_marks=test.total_marks,
            marks_obtained=total_marks,
            accuracy_percentage=accuracy,
            questions_correct=correct_count,
            questions_attempted=len(request.answers),
            duration_seconds=int(duration),
            answers=answer_responses
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting test: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{test_id}/history", response_model=List[dict])
async def get_test_history(
    test_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's attempt history for a specific test.
    """
    try:
        stmt = select(UserMockTestAttempt).where(
            and_(
                UserMockTestAttempt.user_id == current_user.id,
                UserMockTestAttempt.test_id == test_id
            )
        ).order_by(desc(UserMockTestAttempt.completed_at))
        
        result = await db.execute(stmt)
        attempts = result.scalars().all()
        
        return [
            {
                "attempt_id": a.id,
                "total_marks": a.total_marks_obtained,
                "accuracy": a.accuracy_percentage,
                "correct": a.questions_correct,
                "attempted": a.questions_attempted,
                "completed_at": a.completed_at.isoformat() if a.completed_at else None
            }
            for a in attempts
        ]
    except Exception as e:
        logger.error(f"Error fetching test history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
