"""Question endpoints for TechPrep AI.
CRUD operations for interview questions.
"""

from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_admin_user
from app.core.exceptions import NotFoundError
from app.models import (
    Category,
    DifficultyLevel,
    Question,
    QuestionStatus,
    QuestionType,
    Tag,
    Technology,
    Topic,
    User,
)
from app.schemas import QuestionCreate, QuestionUpdate
from app.services import (
    CategoryService,
    QuestionService,
    TechnologyService,
    TopicService,
)

question_routes = APIRouter(prefix="/questions", tags=["Questions"])


def _label(value: str) -> str:
    return value.replace("-", " ").replace("_", " ").title()


def _serialize_question(q: Question, db: Session, include_details: bool = False) -> Dict[str, Any]:
    row = db.execute(
        select(
            Topic.name,
            Category.id,
            Category.name,
            Technology.id,
            Technology.name,
            Technology.slug,
        )
        .join(Category, Topic.category_id == Category.id)
        .join(Technology, Category.technology_id == Technology.id)
        .where(Topic.id == q.topic_id)
    ).first()

    data: Dict[str, Any] = {
        "id": str(q.id),
        "topic_id": str(q.topic_id),
        "question": q.question,
        "short_answer": q.short_answer,
        "detailed_answer": q.detailed_answer,
        "practical_example": q.practical_example,
        "real_world_use_case": q.real_world_use_case,
        "common_mistakes": q.common_mistakes,
        "difficulty": q.difficulty.value,
        "question_type": q.question_type.value,
        "experience_level": q.experience_level,
        "estimated_reading_minutes": q.estimated_reading_minutes,
        "status": q.status.value,
        "is_frequently_asked": q.is_frequently_asked,
        "visibility": q.visibility,
        "created_by": str(q.created_by) if q.created_by else None,
        "topic_name": row[0] if row else None,
        "category_id": str(row[1]) if row else None,
        "category_name": row[2] if row else None,
        "technology_id": str(row[3]) if row else None,
        "technology_name": row[4] if row else None,
        "technology_slug": row[5] if row else None,
        "created_at": q.created_at.isoformat() if q.created_at else None,
        "updated_at": q.updated_at.isoformat() if q.updated_at else None,
    }

    if include_details:
        data["code_examples"] = [
            {
                "id": str(ce.id),
                "question_id": str(ce.question_id),
                "language": ce.language,
                "title": ce.title,
                "source_code": ce.source_code,
                "expected_output": ce.expected_output,
                "explanation": ce.explanation,
                "display_order": ce.display_order,
            }
            for ce in (q.code_examples or [])
        ]
        data["followups"] = [
            {
                "id": str(fu.id),
                "question_id": str(fu.question_id),
                "followup_question": fu.followup_question,
                "followup_answer": fu.followup_answer,
                "display_order": fu.display_order,
            }
            for fu in (q.followups or [])
        ]
        data["options"] = [
            {
                "id": str(opt.id),
                "question_id": str(opt.question_id),
                "option_text": opt.option_text,
                "is_correct": opt.is_correct,
                "explanation": opt.explanation,
                "display_order": opt.display_order,
            }
            for opt in (q.question_options or [])
        ]
        data["references"] = [
            {
                "id": str(ref.id),
                "question_id": str(ref.question_id),
                "title": ref.title,
                "source_url": ref.source_url,
                "verified_at": ref.verified_at.isoformat() if ref.verified_at else None,
            }
            for ref in (q.references or [])
        ]
        data["tags"] = [
            {
                "id": str(tag.id),
                "name": tag.name,
                "slug": tag.slug,
            }
            for tag in (q.tags or [])
        ]

    return data


@question_routes.get("/meta/options", response_model=Dict[str, Any])
async def get_question_options(db: Session = Depends(get_db)):
    """Return dropdown options derived from database tables and enums."""
    technologies = db.execute(
        select(Technology)
        .where(Technology.is_active == True)
        .order_by(Technology.display_order, Technology.name)
    ).scalars().all()
    categories = db.execute(
        select(Category)
        .where(Category.is_active == True)
        .order_by(Category.display_order, Category.name)
    ).scalars().all()
    topics = db.execute(
        select(Topic)
        .where(Topic.is_active == True)
        .order_by(Topic.display_order, Topic.name)
    ).scalars().all()
    tags = db.execute(
        select(Tag).where(Tag.is_active == True).order_by(Tag.name)
    ).scalars().all()
    db_exp_levels = [
        r[0]
        for r in db.execute(
            select(Question.experience_level)
            .where(Question.experience_level.is_not(None), Question.is_active == True)
            .distinct()
            .order_by(Question.experience_level)
        ).all()
        if r[0]
    ]
    db_reading_minutes = sorted(
        {
            r[0]
            for r in db.execute(
                select(Question.estimated_reading_minutes)
                .where(Question.is_active == True)
                .distinct()
            ).all()
            if r[0]
        }
        | {5, 10, 15, 20, 30}
    )

    return {
        "technologies": [
            {"id": str(t.id), "name": t.name, "slug": t.slug, "visibility": t.visibility.value}
            for t in technologies
        ],
        "categories": [
            {"id": str(c.id), "name": c.name, "technology_id": str(c.technology_id)}
            for c in categories
        ],
        "topics": [
            {"id": str(tp.id), "name": tp.name, "category_id": str(tp.category_id)}
            for tp in topics
        ],
        "tags": [
            {"id": str(tag.id), "name": tag.name, "slug": tag.slug}
            for tag in tags
        ],
        "difficulties": [
            {"value": d.value, "label": _label(d.value)} for d in DifficultyLevel
        ],
        "question_types": [
            {"value": qt.value, "label": _label(qt.value)} for qt in QuestionType
        ],
        "statuses": [
            {"value": s.value, "label": _label(s.value)} for s in QuestionStatus
        ],
        "visibilities": [
            {"value": "global", "label": "Global"},
            {"value": "private", "label": "Private"},
        ],
        "experience_levels": db_exp_levels or ["Junior", "Mid-level", "Senior", "Staff"],
        "reading_minutes": db_reading_minutes,
    }


@question_routes.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
@question_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_question(
    payload: QuestionCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Create a new question under a topic. Admin only."""
    topic_service = TopicService()
    topic = topic_service.get_topic(payload.topic_id)
    if topic is None:
        raise NotFoundError("Topic", str(payload.topic_id))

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
        topic_id=payload.topic_id,
        question=payload.question.strip(),
        short_answer=payload.short_answer,
        detailed_answer=payload.detailed_answer,
        practical_example=payload.practical_example,
        real_world_use_case=payload.real_world_use_case,
        common_mistakes=payload.common_mistakes,
        difficulty=DifficultyLevel(payload.difficulty.value),
        question_type=QuestionType(payload.question_type.value),
        experience_level=payload.experience_level,
        estimated_reading_minutes=payload.estimated_reading_minutes,
        status=QuestionStatus(payload.status.value),
        is_frequently_asked=payload.is_frequently_asked,
        visibility=payload.visibility,
    )
    return _serialize_question(question_obj, db)


@question_routes.get("", response_model=Dict[str, Any])
@question_routes.get("/", response_model=Dict[str, Any], include_in_schema=False)
async def list_all_questions(
    technology_id: Optional[UUID] = None,
    category_id: Optional[UUID] = None,
    topic_id: Optional[UUID] = None,
    difficulty: Optional[str] = None,
    question_type: Optional[str] = None,
    status_param: Optional[str] = Query(None, alias="status"),
    visibility: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List all questions with optional filtering and pagination."""
    service = QuestionService()
    questions = service.get_all_questions(
        technology_id=technology_id,
        category_id=category_id,
        topic_id=topic_id,
        difficulty=DifficultyLevel(difficulty) if difficulty else None,
        question_type=QuestionType(question_type) if question_type else None,
        status=QuestionStatus(status_param) if status_param else None,
        visibility=visibility,
        search=search,
        is_active=True,
        skip=skip,
        limit=limit,
    )
    return {
        "questions": [_serialize_question(q, db) for q in questions],
        "total": len(questions),
        "skip": skip,
        "limit": limit,
    }


@question_routes.get("/topics/{topic_id}", response_model=Dict[str, Any])
async def list_questions(
    topic_id: UUID,
    difficulty: Optional[str] = None,
    question_type: Optional[str] = None,
    status_param: Optional[str] = Query(None, alias="status"),
    status_filter: Optional[str] = None,
    visibility: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List questions for a topic with pagination."""
    topic_service = TopicService()
    topic = topic_service.get_topic(topic_id)
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))

    effective_status = status_param or status_filter
    service = QuestionService()
    questions = service.get_all_questions(
        topic_id=topic_id,
        difficulty=DifficultyLevel(difficulty) if difficulty else None,
        question_type=QuestionType(question_type) if question_type else None,
        status=QuestionStatus(effective_status) if effective_status else None,
        visibility=visibility,
        is_active=True,
        skip=skip,
        limit=limit,
    )
    return {
        "questions": [_serialize_question(q, db) for q in questions],
        "total": len(questions),
        "topic_id": str(topic_id),
        "skip": skip,
        "limit": limit,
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
    return _serialize_question(question, db, include_details=True)


@question_routes.put("/{question_id}", response_model=Dict[str, Any])
async def update_question(
    question_id: UUID,
    payload: QuestionUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Update a question. Admin only."""
    service = QuestionService()
    question = service.get_question(question_id)
    if question is None:
        raise NotFoundError("Question", str(question_id))

    update_data: Dict[str, Any] = {}
    if payload.topic_id is not None:
        update_data["topic_id"] = payload.topic_id
    if payload.question is not None:
        update_data["question"] = payload.question.strip()
    if payload.short_answer is not None:
        update_data["short_answer"] = payload.short_answer
    if payload.detailed_answer is not None:
        update_data["detailed_answer"] = payload.detailed_answer
    if payload.practical_example is not None:
        update_data["practical_example"] = payload.practical_example
    if payload.real_world_use_case is not None:
        update_data["real_world_use_case"] = payload.real_world_use_case
    if payload.common_mistakes is not None:
        update_data["common_mistakes"] = payload.common_mistakes
    if payload.difficulty is not None:
        update_data["difficulty"] = DifficultyLevel(payload.difficulty.value)
    if payload.question_type is not None:
        update_data["question_type"] = QuestionType(payload.question_type.value)
    if payload.experience_level is not None:
        update_data["experience_level"] = payload.experience_level
    if payload.estimated_reading_minutes is not None:
        update_data["estimated_reading_minutes"] = payload.estimated_reading_minutes
    if payload.status is not None:
        update_data["status"] = QuestionStatus(payload.status.value)
    if payload.is_frequently_asked is not None:
        update_data["is_frequently_asked"] = payload.is_frequently_asked
    if payload.visibility is not None:
        update_data["visibility"] = payload.visibility

    updated = service.update_question(question_id, **update_data)
    if updated is None:
        raise NotFoundError("Question", str(question_id))
    return _serialize_question(updated, db)


@question_routes.delete("/{question_id}")
async def archive_question(
    question_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a question. Admin only."""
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
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Restore an archived question. Admin only."""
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
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Toggle the frequently asked flag on a question. Admin only."""
    service = QuestionService()
    toggled = service.toggle_frequently_asked(question_id)
    if toggled is None:
        raise NotFoundError("Question", str(question_id))
    return {
        "id": str(toggled.id),
        "is_frequently_asked": toggled.is_frequently_asked,
    }
