"""Topic endpoints for TechPrep AI.
CRUD operations for topics within categories.
"""

from typing import Any, Dict, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_admin_user
from app.core.exceptions import NotFoundError
from app.models import Category, Question, Technology, Topic, User
from app.schemas import TopicCreate, TopicUpdate
from app.services import CategoryService, TopicService

topic_routes = APIRouter(prefix="/topics", tags=["Topics"])


def _serialize_topic(t: Topic, db: Session) -> Dict[str, Any]:
    question_count = (
        db.execute(
            select(func.count(Question.id)).where(
                Question.topic_id == t.id, Question.is_active == True
            )
        ).scalar()
        or 0
    )
    row = db.execute(
        select(Category.name, Technology.id, Technology.name)
        .join(Technology, Category.technology_id == Technology.id)
        .where(Category.id == t.category_id)
    ).first()
    return {
        "id": str(t.id),
        "name": t.name,
        "description": t.description,
        "display_order": t.display_order,
        "is_active": t.is_active,
        "category_id": str(t.category_id),
        "category_name": row[0] if row else None,
        "technology_id": str(row[1]) if row else None,
        "technology_name": row[2] if row else None,
        "question_count": question_count,
        "created_at": t.created_at.isoformat() if t.created_at else None,
        "updated_at": t.updated_at.isoformat() if t.updated_at else None,
    }


@topic_routes.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
@topic_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_topic(
    payload: TopicCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Create a new topic under a category. Admin only."""
    cat_service = CategoryService()
    category = cat_service.get_category(payload.category_id)
    if category is None:
        raise NotFoundError("Category", str(payload.category_id))

    service = TopicService()
    topic = service.create_topic(
        name=payload.name.strip(),
        category_id=payload.category_id,
        description=payload.description,
        is_active=payload.is_active,
    )
    return _serialize_topic(topic, db)


@topic_routes.get("", response_model=Dict[str, Any])
@topic_routes.get("/", response_model=Dict[str, Any], include_in_schema=False)
async def list_all_topics(
    category_id: Optional[UUID] = None,
    technology_id: Optional[UUID] = None,
    is_active: Optional[bool] = True,
    db: Session = Depends(get_db),
):
    """List all topics, optionally filtered by category or technology."""
    service = TopicService()
    topics = service.get_all_topics(
        category_id=category_id,
        technology_id=technology_id,
        is_active=is_active,
    )
    return {
        "topics": [_serialize_topic(t, db) for t in topics],
        "total": len(topics),
    }


@topic_routes.get("/categories/{category_id}", response_model=Dict[str, Any])
async def list_topics(
    category_id: UUID,
    is_active: Optional[bool] = True,
    db: Session = Depends(get_db),
):
    """List topics for a category."""
    cat_service = CategoryService()
    category = cat_service.get_category(category_id)
    if category is None:
        raise NotFoundError("Category", str(category_id))

    service = TopicService()
    topics = service.get_all_topics(
        category_id=category_id,
        is_active=is_active,
    )
    return {
        "topics": [_serialize_topic(t, db) for t in topics],
        "total": len(topics),
    }


@topic_routes.get("/{topic_id}", response_model=Dict[str, Any])
async def get_topic(
    topic_id: UUID,
    db: Session = Depends(get_db),
):
    """Get a specific topic by ID."""
    service = TopicService()
    topic = service.get_topic(topic_id)
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))
    return _serialize_topic(topic, db)


@topic_routes.put("/{topic_id}", response_model=Dict[str, Any])
async def update_topic(
    topic_id: UUID,
    payload: TopicUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Update a topic. Admin only."""
    service = TopicService()
    topic = service.get_topic(topic_id)
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))

    update_data: Dict[str, Any] = {}
    if payload.name is not None:
        update_data["name"] = payload.name.strip()
    if payload.description is not None:
        update_data["description"] = payload.description
    if payload.display_order is not None:
        update_data["display_order"] = payload.display_order
    if payload.is_active is not None:
        update_data["is_active"] = payload.is_active

    updated = service.update_topic(topic_id, **update_data)
    if updated is None:
        raise NotFoundError("Topic", str(topic_id))
    return _serialize_topic(updated, db)


@topic_routes.delete("/{topic_id}")
async def archive_topic(
    topic_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a topic. Admin only."""
    service = TopicService()
    archived = service.archive_topic(topic_id)
    if archived is None:
        raise NotFoundError("Topic", str(topic_id))
    return {
        "message": "Topic archived successfully",
        "topic_id": str(topic_id),
    }


@topic_routes.post("/{topic_id}/restore")
async def restore_topic(
    topic_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Restore an archived topic. Admin only."""
    service = TopicService()
    restored = service.restore_topic(topic_id)
    if restored is None:
        raise NotFoundError("Topic", str(topic_id))
    return {
        "message": "Topic restored successfully",
        "topic_id": str(topic_id),
    }
