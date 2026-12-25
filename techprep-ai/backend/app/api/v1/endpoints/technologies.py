"""Technology endpoints for TechPrep AI.
CRUD operations for technologies (Python, AI Engineer, etc.).
"""

from typing import Any, Dict, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_admin_user
from app.core.exceptions import NotFoundError
from app.models import (
    Category,
    PracticeSession,
    Question,
    Technology,
    TechnologyVisibility,
    Topic,
    User,
)
from app.schemas import TechnologyCreate, TechnologyUpdate
from app.services import TechnologyService

technology_routes = APIRouter(prefix="/technologies", tags=["Technologies"])


def _serialize_technology(t: Technology, db: Session) -> Dict[str, Any]:
    category_count = (
        db.execute(
            select(func.count(Category.id)).where(
                Category.technology_id == t.id, Category.is_active == True
            )
        ).scalar()
        or 0
    )
    question_count = (
        db.execute(
            select(func.count(Question.id))
            .join(Topic, Question.topic_id == Topic.id)
            .join(Category, Topic.category_id == Category.id)
            .where(Category.technology_id == t.id, Question.is_active == True)
        ).scalar()
        or 0
    )
    return {
        "id": str(t.id),
        "name": t.name,
        "slug": t.slug,
        "description": t.description,
        "icon": t.icon,
        "colour": t.colour,
        "display_order": t.display_order,
        "visibility": t.visibility.value,
        "is_active": t.is_active,
        "owner_id": str(t.owner_id) if t.owner_id else None,
        "category_count": category_count,
        "question_count": question_count,
        "created_at": t.created_at.isoformat() if t.created_at else None,
        "updated_at": t.updated_at.isoformat() if t.updated_at else None,
    }


@technology_routes.get("/stats/summary", response_model=Dict[str, Any])
async def get_summary_stats(db: Session = Depends(get_db)):
    """Return real aggregate counts from the database for dashboard and overview pages."""
    return {
        "technologies": db.execute(
            select(func.count(Technology.id)).where(Technology.is_active == True)
        ).scalar()
        or 0,
        "categories": db.execute(
            select(func.count(Category.id)).where(Category.is_active == True)
        ).scalar()
        or 0,
        "topics": db.execute(
            select(func.count(Topic.id)).where(Topic.is_active == True)
        ).scalar()
        or 0,
        "questions": db.execute(
            select(func.count(Question.id)).where(Question.is_active == True)
        ).scalar()
        or 0,
        "practice_sessions": db.execute(
            select(func.count(PracticeSession.id))
        ).scalar()
        or 0,
    }


@technology_routes.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
@technology_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_technology(
    payload: TechnologyCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Create a new technology. Admin only."""
    service = TechnologyService()
    technology = service.create_technology(
        name=payload.name.strip(),
        slug=payload.slug.strip(),
        description=payload.description,
        icon=payload.icon,
        colour=payload.colour,
        visibility=TechnologyVisibility(payload.visibility.value),
        is_active=payload.is_active,
    )
    return _serialize_technology(technology, db)


@technology_routes.get("", response_model=Dict[str, Any])
@technology_routes.get("/", response_model=Dict[str, Any], include_in_schema=False)
async def list_technologies(
    visibility: Optional[str] = None,
    is_active: Optional[bool] = True,
    db: Session = Depends(get_db),
):
    """List technologies with optional filtering."""
    service = TechnologyService()
    tech_visibility = TechnologyVisibility(visibility) if visibility else None
    technologies = service.get_all_technologies(
        visibility=tech_visibility,
        is_active=is_active,
    )
    return {
        "technologies": [_serialize_technology(t, db) for t in technologies],
        "total": len(technologies),
    }


@technology_routes.get("/global", response_model=Dict[str, Any])
async def list_global_technologies(db: Session = Depends(get_db)):
    """List all global active technologies."""
    service = TechnologyService()
    technologies = service.get_global_technologies()
    return {
        "technologies": [_serialize_technology(t, db) for t in technologies],
        "total": len(technologies),
    }


@technology_routes.get("/{technology_id}", response_model=Dict[str, Any])
async def get_technology(
    technology_id: UUID,
    db: Session = Depends(get_db),
):
    """Get a specific technology by ID."""
    service = TechnologyService()
    technology = service.get_technology(technology_id)
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))
    return _serialize_technology(technology, db)


@technology_routes.put("/{technology_id}", response_model=Dict[str, Any])
async def update_technology(
    technology_id: UUID,
    payload: TechnologyUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Update a technology. Admin only."""
    service = TechnologyService()
    technology = service.get_technology(technology_id)
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))

    update_data: Dict[str, Any] = {}
    if payload.name is not None:
        update_data["name"] = payload.name.strip()
    if payload.slug is not None:
        update_data["slug"] = payload.slug.strip().lower().replace(" ", "-").replace("_", "-")
    if payload.description is not None:
        update_data["description"] = payload.description
    if payload.icon is not None:
        update_data["icon"] = payload.icon
    if payload.colour is not None:
        update_data["colour"] = payload.colour
    if payload.display_order is not None:
        update_data["display_order"] = payload.display_order
    if payload.visibility is not None:
        update_data["visibility"] = TechnologyVisibility(payload.visibility.value)
    if payload.is_active is not None:
        update_data["is_active"] = payload.is_active

    updated = service.update_technology(technology_id, **update_data)
    if updated is None:
        raise NotFoundError("Technology", str(technology_id))
    return _serialize_technology(updated, db)


@technology_routes.delete("/{technology_id}")
async def archive_technology(
    technology_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a technology. Admin only."""
    service = TechnologyService()
    archived = service.archive_technology(technology_id)
    if archived is None:
        raise NotFoundError("Technology", str(technology_id))
    return {
        "message": "Technology archived successfully",
        "technology_id": str(technology_id),
    }


@technology_routes.post("/{technology_id}/restore")
async def restore_technology(
    technology_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Restore an archived technology. Admin only."""
    service = TechnologyService()
    restored = service.restore_technology(technology_id)
    if restored is None:
        raise NotFoundError("Technology", str(technology_id))
    return {
        "message": "Technology restored successfully",
        "technology_id": str(technology_id),
    }


@technology_routes.post("/{technology_id}/activate")
async def activate_technology(
    technology_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Activate a technology. Admin only."""
    service = TechnologyService()
    technology = service.get_technology(technology_id)
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))
    updated = service.update_technology(technology_id, is_active=True)
    if updated is None:
        raise NotFoundError("Technology", str(technology_id))
    return {
        "message": "Technology activated successfully",
        "technology_id": str(technology_id),
    }
