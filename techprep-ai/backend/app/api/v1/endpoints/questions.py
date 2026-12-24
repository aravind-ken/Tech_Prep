"""Question endpoints for TechPrep AI.
CRUD operations for interview questions.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any, List

from app.core.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models import (
    User, Technology, Category, Topic, Question,
    DifficultyLevel, QuestionType, QuestionStatus
)
from app.schemas import QuestionCreate, QuestionRead
from app.services import (
    QuestionService, TopicService, CategoryService, TechnologyService
)

question_routes = APIRouter(prefix="/questions", tags=["Questions"])


@question_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_question(
    topic_id: UUID,
    question: str,
    short_answer: Optional[str] = None,
    detailed_answer: Optional[str] = None,
    practical_example: Optional[str] = None,
    real_world_use_case: Optional[str] = None,
    common_mistakes: Optional[str] = None,
    difficulty: str = "beginner",
    question_type: str = "theoretical",
    experience_level: Optional[str] = None,
    estimated_reading_minutes: int = 5,
    status: str = "draft",
    is_frequently_asked: bool = False,
    visibility: str = "global",
    db: Session = Depends(get_db),
):
    """Create a new question under a topic."""
    topic_service = TopicService()
    topic = topic_service.get_topic(topic_id)
    
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))
    
    cat_service = CategoryService()
    category = cat_service.get_category(topic.category_id)
    
    if category is None:
        raise NotFoundError("Category", str(topic.category_id))
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology is None:
        raise NotFoundError("Technology", str(category.technology_id))
    
    service = QuestionService()
    question_obj = service.create_question(
        topic_id=topic_id,
        question=question,
        short_answer=short_answer,
        detailed_answer=detailed_answer,
        practical_example=practical_example,
        real_world_use_case=real_world_use_case,
        common_mistakes=common_mistakes,
        difficulty=DifficultyLevel(difficulty),
        question_type=QuestionType(question_type),
        experience_level=experience_level,
        estimated_reading_minutes=estimated_reading_minutes,
        status=QuestionStatus(status),
        is_frequently_asked=is_frequently_asked,
        visibility=visibility,
    )
    
    return {
        "id": str(question_obj.id),
        "question": question_obj.question[:100] + "..." if len(question_obj.question) > 100 else question_obj.question,
        "short_answer": question_obj.short_answer,
        "difficulty": question_obj.difficulty.value,
        "question_type": question_obj.question_type.value,
        "status": question_obj.status.value,
        "visibility": question_obj.visibility,
        "is_frequently_asked": question_obj.is_frequently_asked,
        "estimated_reading_minutes": question_obj.estimated_reading_minutes,
    }


@question_routes.get("/topics/{topic_id}", response_model=Dict[str, Any])
async def list_questions(
    topic_id: UUID,
    difficulty: Optional[str] = None,
    status_filter: Optional[str] = None,
    visibility: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List questions for a topic."""
    topic_service = TopicService()
    topic = topic_service.get_topic(topic_id)
    
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))
    
    service = QuestionService()
    questions = service.get_questions_by_topic(topic_id)
    
    # Apply filters
    if difficulty:
        questions = [q for q in questions if q.difficulty == DifficultyLevel(difficulty)]
    if status_filter:
        questions = [q for q in questions if q.status == QuestionStatus(status_filter)]
    if visibility:
        questions = [q for q in questions if q.visibility == visibility]
    
    return {
        "questions": [
            {
                "id": str(q.id),
                "question": q.question[:100] + "..." if len(q.question) > 100 else q.question,
                "short_answer": q.short_answer[:100] + "..." if q.short_answer and len(q.short_answer) > 100 else q.short_answer,
                "difficulty": q.difficulty.value,
                "question_type": q.question_type.value,
                "status": q.status.value,
                "visibility": q.visibility,
                "is_frequently_asked": q.is_frequently_asked,
                "topic_id": str(q.topic_id),
            }
            for q in questions
        ],
        "total": len(questions),
        "topic_id": str(topic_id),
    }


@question_routes.get("/{question_id}", response_model=Dict[str, Any])
async def get_question(
    question_id: UUID,
    db: Session = Depends(get_db),
):
    """Get a specific question by ID."""
    service = QuestionService()
    question = service.get_question(question_id)
    
    if question is None:
        raise NotFoundError("Question", str(question_id))
    
    # Get related data
    topic_service = TopicService()
    topic = topic_service.get_topic(question.topic_id) if question.topic_id else None
    
    cat_service = CategoryService()
    category = cat_service.get_category(topic.category_id) if topic and topic.category_id else None
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id) if category and category.technology_id else None
    
    return {
        "id": str(question.id),
        "topic_id": str(question.topic_id),
        "question": question.question,
        "short_answer": question.short_answer,
        "detailed_answer": question.detailed_answer,
        "practical_example": question.practical_example,
        "real_world_use_case": question.real_world_use_case,
        "common_mistakes": question.common_mistakes,
        "difficulty": question.difficulty.value,
        "question_type": question.question_type.value,
        "experience_level": question.experience_level,
        "estimated_reading_minutes": question.estimated_reading_minutes,
        "status": question.status.value,
        "is_frequently_asked": question.is_frequently_asked,
        "visibility": question.visibility,
        "created_by": str(question.created_by) if question.created_by else None,
        "topic_name": topic.name if topic else None,
        "category_name": category.name if category else None,
        "technology_name": technology.name if technology else None,
        "created_at": question.created_at.isoformat() if question.created_at else None,
        "updated_at": question.updated_at.isoformat() if question.updated_at else None,
    }


@question_routes.put("/{question_id}", response_model=Dict[str, Any])
async def update_question(
    question_id: UUID,
    difficulty: Optional[str] = None,
    status: Optional[str] = None,
    is_frequently_asked: Optional[bool] = None,
    visibility: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Update a question."""
    service = QuestionService()
    question = service.get_question(question_id)
    
    if question is None:
        raise NotFoundError("Question", str(question_id))
    
    update_data = {}
    if difficulty is not None:
        update_data["difficulty"] = DifficultyLevel(difficulty)
    if status is not None:
        update_data["status"] = QuestionStatus(status)
    if is_frequently_asked is not None:
        update_data["is_frequently_asked"] = is_frequently_asked
    if visibility is not None:
        update_data["visibility"] = visibility
    
    updated = service.update_question(question_id, **update_data)
    
    if updated is None:
        raise NotFoundError("Question", str(question_id))
    
    return {
        "id": str(updated.id),
        "question": updated.question[:100] + "..." if len(updated.question) > 100 else updated.question,
        "difficulty": updated.difficulty.value,
        "status": updated.status.value,
        "is_frequently_asked": updated.is_frequently_asked,
        "visibility": updated.visibility,
    }


@question_routes.delete("/{question_id}")
async def archive_question(
    question_id: UUID,
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a question."""
    service = QuestionService()
    archived = service.archive_question(question_id)
    
    if archived is None:
        raise NotFoundError("Question", str(question_id))
    
    return {
        "message": "Question archived successfully",
        "question_id": str(question_id),
    }


@question_routes.post("/{question_id}/restore")
async def restore_question(
    question_id: UUID,
    db: Session = Depends(get_db),
):
    """Restore an archived question."""
    service = QuestionService()
    restored = service.restore_question(question_id)
    
    if restored is None:
        raise NotFoundError("Question", str(question_id))
    
    return {
        "message": "Question restored successfully",
        "question_id": str(question_id),
    }


@question_routes.post("/{question_id}/toggle-frequently-asked")
async def toggle_frequently_asked(
    question_id: UUID,
    db: Session = Depends(get_db),
):
    """Toggle the frequently asked flag on a question."""
    service = QuestionService()
    toggled = service.toggle_frequently_asked(question_id)
    
    if toggled is None:
        raise NotFoundError("Question", str(question_id))
    
    return {
        "id": str(toggled.id),
        "is_frequently_asked": toggled.is_frequently_asked,
    }