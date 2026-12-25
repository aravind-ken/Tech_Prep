"""Practice session endpoints for TechPrep AI.
Learner practice functionality: create sessions, answer questions, track progress.
Practice is available to all authenticated users (learners and admins), but users
can only access their own sessions.
"""

from typing import Any, Dict, List
from uuid import UUID
from datetime import datetime, timezone, timedelta
import random

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundError, BadRequestError, ForbiddenError
from app.models import (
    User,
    PracticeSession,
    PracticeSessionType,
    PracticeSessionStatus,
    Question,
    QuestionStatus,
    PracticeAnswer,
    QuestionProgress,
    QuestionProgressStatus,
    Topic,
    Category,
)
from app.schemas import (
    PracticeSessionCreate,
    PracticeAnswerCreate,
)

practice_routes = APIRouter(prefix="/practice", tags=["Practice"])


def _serialize_session(s: PracticeSession) -> Dict[str, Any]:
    return {
        "id": str(s.id),
        "user_id": str(s.user_id),
        "technology_id": str(s.technology_id) if s.technology_id else None,
        "session_type": s.session_type.value if hasattr(s.session_type, "value") else s.session_type,
        "total_questions": s.total_questions,
        "started_at": s.started_at.isoformat() if s.started_at else None,
        "completed_at": s.completed_at.isoformat() if s.completed_at else None,
        "score": s.score,
        "status": s.status.value if hasattr(s.status, "value") else s.status,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


def _serialize_answer(a: PracticeAnswer, db: Session) -> Dict[str, Any]:
    question = db.execute(select(Question).where(Question.id == a.question_id)).scalar_one_or_none()
    return {
        "id": str(a.id),
        "session_id": str(a.session_id),
        "question_id": str(a.question_id),
        "submitted_answer": a.submitted_answer,
        "self_rating": a.self_rating,
        "is_correct": a.is_correct,
        "feedback": a.feedback,
        "answered_at": a.answered_at.isoformat() if a.answered_at else None,
        "question": {
            "id": str(question.id) if question else None,
            "question": question.question if question else None,
            "short_answer": question.short_answer if question else None,
            "detailed_answer": question.detailed_answer if question else None,
            "difficulty": question.difficulty.value if question and hasattr(question.difficulty, "value") else question.difficulty if question else None,
            "question_type": question.question_type.value if question and hasattr(question.question_type, "value") else question.question_type if question else None,
        } if question else None,
    }


@practice_routes.post(
    "/sessions",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
)
@practice_routes.post(
    "/sessions/",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
async def create_practice_session(
    payload: PracticeSessionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Create a new practice session for the current user."""
    session = PracticeSession(
        user_id=current_user.id,
        technology_id=payload.technology_id,
        session_type=payload.session_type,
        total_questions=payload.total_questions,
        status=PracticeSessionStatus.IN_PROGRESS,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return _serialize_session(session)


@practice_routes.get("/sessions/me", response_model=Dict[str, Any])
async def list_my_practice_sessions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """List all practice sessions for the current user."""
    stmt = select(PracticeSession).where(
        PracticeSession.user_id == current_user.id,
    ).order_by(PracticeSession.started_at.desc())
    sessions = db.execute(stmt).scalars().all()
    return {
        "sessions": [_serialize_session(s) for s in sessions],
        "total": len(sessions),
    }


@practice_routes.get("/sessions/{session_id}", response_model=Dict[str, Any])
async def get_practice_session(
    session_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get a practice session with questions for the practice UI."""
    session = db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id)
    ).scalar_one_or_none()
    if session is None:
        raise NotFoundError("Practice session", str(session_id))

    if session.user_id != current_user.id:
        raise ForbiddenError("You can only access your own practice sessions")

    # Select active, published, global questions for this session
    stmt = (
        select(Question)
        .join(Topic, Question.topic_id == Topic.id)
        .join(Category, Topic.category_id == Category.id)
        .where(
            Question.is_active == True,
            Question.status == QuestionStatus.PUBLISHED,
            Question.visibility == "global",
        )
    )

    if session.technology_id:
        stmt = stmt.where(Category.technology_id == session.technology_id)

    questions = db.execute(stmt).scalars().all()

    # Randomly select up to total_questions
    if len(questions) > session.total_questions:
        questions = random.sample(questions, session.total_questions)

    question_data = []
    for q in questions:
        question_data.append(
            {
                "id": str(q.id),
                "topic_id": str(q.topic_id),
                "question": q.question,
                "short_answer": q.short_answer,
                "detailed_answer": q.detailed_answer,
                "practical_example": q.practical_example,
                "real_world_use_case": q.real_world_use_case,
                "common_mistakes": q.common_mistakes,
                "difficulty": q.difficulty.value if hasattr(q.difficulty, "value") else q.difficulty,
                "question_type": q.question_type.value if hasattr(q.question_type, "value") else q.question_type,
                "experience_level": q.experience_level,
                "estimated_reading_minutes": q.estimated_reading_minutes,
                "visibility": q.visibility,
                "created_at": q.created_at.isoformat() if q.created_at else None,
            }
        )

    return {
        "session": _serialize_session(session),
        "questions": question_data,
        "total_questions": len(question_data),
    }


@practice_routes.post(
    "/sessions/{session_id}/answers",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
)
@practice_routes.post(
    "/sessions/{session_id}/answers/",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
async def submit_practice_answer(
    session_id: UUID,
    payload: PracticeAnswerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Submit an answer for a practice session question."""
    session = db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id)
    ).scalar_one_or_none()
    if session is None:
        raise NotFoundError("Practice session", str(session_id))

    if session.user_id != current_user.id:
        raise ForbiddenError("You can only answer in your own practice sessions")

    if session.status != PracticeSessionStatus.IN_PROGRESS:
        raise BadRequestError("This session is not in progress")

    # Verify the question exists
    question = db.execute(
        select(Question).where(Question.id == payload.question_id)
    ).scalar_one_or_none()
    if question is None:
        raise NotFoundError("Question", str(payload.question_id))

    now = datetime.now(timezone.utc)

    # Check if an answer already exists for this session-question pair
    existing = db.execute(
        select(PracticeAnswer).where(
            PracticeAnswer.session_id == session_id,
            PracticeAnswer.question_id == payload.question_id,
        )
    ).scalar_one_or_none()

    if existing:
        existing.submitted_answer = payload.submitted_answer
        existing.self_rating = payload.self_rating
        existing.is_correct = payload.is_correct
        existing.answered_at = now
        db.add(existing)
        answer = existing
    else:
        answer = PracticeAnswer(
            session_id=session_id,
            question_id=payload.question_id,
            submitted_answer=payload.submitted_answer,
            self_rating=payload.self_rating,
            is_correct=payload.is_correct,
            answered_at=now,
        )
        db.add(answer)

    # Update question progress (spaced-repetition tracking)
    progress = db.execute(
        select(QuestionProgress).where(
            QuestionProgress.user_id == current_user.id,
            QuestionProgress.question_id == payload.question_id,
        )
    ).scalar_one_or_none()

    days_to_next = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}
    days = days_to_next.get(payload.self_rating, 7)
    next_review = now + timedelta(days=days)
    completed = QuestionProgressStatus.COMPLETED if payload.is_correct else QuestionProgressStatus.LEARNING

    if progress:
        progress.status = completed
        progress.confidence_level = payload.self_rating
        progress.revision_count += 1
        progress.last_reviewed_at = now
        if completed == QuestionProgressStatus.COMPLETED:
            progress.completed_at = now
        progress.next_review_at = next_review
        db.add(progress)
    else:
        progress = QuestionProgress(
            user_id=current_user.id,
            question_id=payload.question_id,
            status=completed,
            confidence_level=payload.self_rating,
            revision_count=1,
            last_reviewed_at=now,
            next_review_at=next_review,
        )
        if completed == QuestionProgressStatus.COMPLETED:
            progress.completed_at = now
        db.add(progress)

    db.commit()
    db.refresh(answer)

    return {
        "id": str(answer.id),
        "session_id": str(answer.session_id),
        "question_id": str(answer.question_id),
        "submitted_answer": answer.submitted_answer,
        "self_rating": answer.self_rating,
        "is_correct": answer.is_correct,
        "feedback": answer.feedback,
        "answered_at": answer.answered_at.isoformat() if answer.answered_at else None,
        "message": "Answer submitted successfully",
    }


@practice_routes.get("/sessions/{session_id}/answers", response_model=Dict[str, Any])
async def list_practice_answers(
    session_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """List all answers for a practice session."""
    session = db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id)
    ).scalar_one_or_none()
    if session is None:
        raise NotFoundError("Practice session", str(session_id))

    if session.user_id != current_user.id:
        raise ForbiddenError("You can only access your own practice sessions")

    stmt = select(PracticeAnswer).where(
        PracticeAnswer.session_id == session_id,
    ).order_by(PracticeAnswer.answered_at)
    answers = db.execute(stmt).scalars().all()

    return {
        "answers": [_serialize_answer(a, db) for a in answers],
        "total": len(answers),
    }


@practice_routes.post("/sessions/{session_id}/complete", response_model=Dict[str, Any])
async def complete_practice_session(
    session_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Complete a practice session and calculate the final score."""
    session = db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id)
    ).scalar_one_or_none()
    if session is None:
        raise NotFoundError("Practice session", str(session_id))

    if session.user_id != current_user.id:
        raise ForbiddenError("You can only complete your own practice sessions")

    if session.status == PracticeSessionStatus.COMPLETED:
        raise BadRequestError("Session is already completed")

    # Calculate score from answers
    answers = db.execute(
        select(PracticeAnswer).where(PracticeAnswer.session_id == session_id),
    ).scalars().all()

    if not answers:
        score = 0
    else:
        correct_count = sum(1 for a in answers if a.is_correct)
        score = int(round((correct_count / len(answers)) * 100))

    session.score = score
    session.status = PracticeSessionStatus.COMPLETED
    session.completed_at = datetime.now(timezone.utc)
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session": _serialize_session(session),
        "score": score,
        "total_answers": len(answers),
        "correct_answers": sum(1 for a in answers if a.is_correct),
        "message": "Practice session completed successfully",
    }
