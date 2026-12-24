"""Topic endpoints for TechPrep AI.
CRUD operations for topics within categories.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any, List

from app.core.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models import User, Technology, Category, Topic
from app.schemas import TopicCreate, TopicRead
from app.services import TopicService, CategoryService

topic_routes = APIRouter(prefix="/topics", tags=["Topics"])


@topic_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_topic(
    category_id: UUID,
    name: str,
    description: Optional[str] = None,
    is_active: bool = True,
    db: Session = Depends(get_db),
):
    """Create a new topic under a category."""
    cat_service = CategoryService()
    category = cat_service.get_category(category_id)
    
    if category is None:
        raise NotFoundError("Category", str(category_id))
    
    service = TopicService()
    topic = service.create_topic(
        name=name,
        category_id=category_id,
        description=description,
        is_active=is_active,
    )
    
    return {
        "id": str(topic.id),
        "name": topic.name,
        "description": topic.description,
        "display_order": topic.display_order,
        "is_active": topic.is_active,
        "category_id": str(topic.category_id),
    }


@topic_routes.get("/categories/{category_id}", response_model=Dict[str, Any])
async def list_topics(
    category_id: UUID,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """List topics for a category."""
    cat_service = CategoryService()
    category = cat_service.get_category(category_id)
    
    if category is None:
        raise NotFoundError("Category", str(category_id))
    
    service = TopicService()
    topics = service.get_topics_by_category(category_id)
    
    if is_active is not None:
        topics = [t for t in topics if t.is_active == is_active]
    
    return {
        "topics": [
            {
                "id": str(t.id),
                "name": t.name,
                "description": t.description,
                "display_order": t.display_order,
                "is_active": t.is_active,
                "category_id": str(t.category_id),
            }
            for t in topics
        ],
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
    
    return {
        "id": str(topic.id),
        "name": topic.name,
        "description": topic.description,
        "display_order": topic.display_order,
        "is_active": topic.is_active,
        "category_id": str(topic.category_id),
    }


@topic_routes.put("/{topic_id}", response_model=Dict[str, Any])
async def update_topic(
    topic_id: UUID,
    name: Optional[str] = None,
    description: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """Update a topic."""
    service = TopicService()
    topic = service.get_topic(topic_id)
    
    if topic is None:
        raise NotFoundError("Topic", str(topic_id))
    
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if description is not None:
        update_data["description"] = description
    if is_active is not None:
        update_data["is_active"] = is_active
    
    updated = service.update_topic(topic_id, **update_data)
    
    if updated is None:
        raise NotFoundError("Topic", str(topic_id))
    
    return {
        "id": str(updated.id),
        "name": updated.name,
        "description": updated.description,
        "is_active": updated.is_active,
    }


@topic_routes.delete("/{topic_id}")
async def archive_topic(
    topic_id: UUID,
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a topic."""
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
    db: Session = Depends(get_db),
):
    """Restore an archived topic."""
    service = TopicService()
    restored = service.restore_topic(topic_id)
    
    if restored is None:
        raise NotFoundError("Topic", str(topic_id))
    
    return {
        "message": "Topic restored successfully",
        "topic_id": str(topic_id),
    }