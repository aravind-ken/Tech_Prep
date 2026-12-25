"""Category endpoints for TechPrep AI.
CRUD operations for categories within technologies.
"""

from typing import Any, Dict, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_admin_user
from app.core.exceptions import NotFoundError
from app.models import Category, CategoryVisibility, Technology, Topic, User
from app.schemas import CategoryCreate, CategoryUpdate
from app.services import CategoryService, TechnologyService

category_routes = APIRouter(prefix="/categories", tags=["Categories"])


def _serialize_category(c: Category, db: Session) -> Dict[str, Any]:
    topic_count = (
        db.execute(
            select(func.count(Topic.id)).where(
                Topic.category_id == c.id, Topic.is_active == True
            )
        ).scalar()
        or 0
    )
    tech = db.execute(
        select(Technology.name).where(Technology.id == c.technology_id)
    ).scalar_one_or_none()
    return {
        "id": str(c.id),
        "name": c.name,
        "description": c.description,
        "display_order": c.display_order,
        "visibility": c.visibility.value,
        "is_active": c.is_active,
        "technology_id": str(c.technology_id),
        "technology_name": tech,
        "total_topics": topic_count,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "updated_at": c.updated_at.isoformat() if c.updated_at else None,
    }


@category_routes.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
@category_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_category(
    payload: CategoryCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Create a new category under a technology. Admin only."""
    tech_service = TechnologyService()
    technology = tech_service.get_technology(payload.technology_id)
    if technology is None:
        raise NotFoundError("Technology", str(payload.technology_id))

    service = CategoryService()
    category = service.create_category(
        name=payload.name.strip(),
        technology_id=payload.technology_id,
        description=payload.description,
        visibility=CategoryVisibility(payload.visibility.value),
        is_active=payload.is_active,
    )
    return _serialize_category(category, db)


@category_routes.get("", response_model=Dict[str, Any])
@category_routes.get("/", response_model=Dict[str, Any], include_in_schema=False)
async def list_all_categories(
    technology_id: Optional[UUID] = None,
    is_active: Optional[bool] = True,
    db: Session = Depends(get_db),
):
    """List all categories, optionally filtered by technology."""
    service = CategoryService()
    categories = service.get_all_categories(
        technology_id=technology_id,
        is_active=is_active,
    )
    return {
        "categories": [_serialize_category(c, db) for c in categories],
        "total": len(categories),
    }


@category_routes.get("/technologies/{technology_id}", response_model=Dict[str, Any])
async def list_categories(
    technology_id: UUID,
    is_active: Optional[bool] = True,
    db: Session = Depends(get_db),
):
    """List categories for a technology."""
    tech_service = TechnologyService()
    technology = tech_service.get_technology(technology_id)
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))

    service = CategoryService()
    categories = service.get_all_categories(
        technology_id=technology_id,
        is_active=is_active,
    )
    return {
        "categories": [_serialize_category(c, db) for c in categories],
        "total": len(categories),
    }


@category_routes.get("/{category_id}", response_model=Dict[str, Any])
async def get_category(
    category_id: UUID,
    db: Session = Depends(get_db),
):
    """Get a specific category by ID."""
    service = CategoryService()
    category = service.get_category(category_id)
    if category is None:
        raise NotFoundError("Category", str(category_id))
    return _serialize_category(category, db)


@category_routes.put("/{category_id}", response_model=Dict[str, Any])
async def update_category(
    category_id: UUID,
    payload: CategoryUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Update a category. Admin only."""
    service = CategoryService()
    category = service.get_category(category_id)
    if category is None:
        raise NotFoundError("Category", str(category_id))

    update_data: Dict[str, Any] = {}
    if payload.name is not None:
        update_data["name"] = payload.name.strip()
    if payload.description is not None:
        update_data["description"] = payload.description
    if payload.display_order is not None:
        update_data["display_order"] = payload.display_order
    if payload.visibility is not None:
        update_data["visibility"] = CategoryVisibility(payload.visibility.value)
    if payload.is_active is not None:
        update_data["is_active"] = payload.is_active

    updated = service.update_category(category_id, **update_data)
    if updated is None:
        raise NotFoundError("Category", str(category_id))
    return _serialize_category(updated, db)


@category_routes.delete("/{category_id}")
async def archive_category(
    category_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a category. Admin only."""
    service = CategoryService()
    archived = service.archive_category(category_id)
    if archived is None:
        raise NotFoundError("Category", str(category_id))
    return {
        "message": "Category archived successfully",
        "category_id": str(category_id),
    }


@category_routes.post("/{category_id}/restore")
async def restore_category(
    category_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """Restore an archived category. Admin only."""
    service = CategoryService()
    restored = service.restore_category(category_id)
    if restored is None:
        raise NotFoundError("Category", str(category_id))
    return {
        "message": "Category restored successfully",
        "category_id": str(category_id),
    }
