"""Category endpoints for TechPrep AI.
CRUD operations for categories within technologies.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any, List

from app.core.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models import User, Technology, Category, CategoryVisibility, UserRole
from app.schemas import CategoryCreate, CategoryRead
from app.services import CategoryService, TechnologyService

category_routes = APIRouter(prefix="/categories", tags=["Categories"])


@category_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_category(
    technology_id: UUID,
    name: str,
    description: Optional[str] = None,
    visibility: str = "global",
    is_active: bool = True,
    db: Session = Depends(get_db),
):
    """Create a new category under a technology."""
    tech_service = TechnologyService()
    technology = tech_service.get_technology(technology_id)
    
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))
    
    service = CategoryService()
    category = service.create_category(
        name=name,
        technology_id=technology_id,
        description=description,
        visibility=CategoryVisibility(visibility),
        is_active=is_active,
    )
    
    return {
        "id": str(category.id),
        "name": category.name,
        "description": category.description,
        "display_order": category.display_order,
        "visibility": category.visibility.value,
        "is_active": category.is_active,
        "technology_id": str(category.technology_id),
    }


@category_routes.get("/technologies/{technology_id}", response_model=Dict[str, Any])
async def list_categories(
    technology_id: UUID,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """List categories for a technology."""
    tech_service = TechnologyService()
    technology = tech_service.get_technology(technology_id)
    
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))
    
    service = CategoryService()
    categories = service.get_categories_by_technology(technology_id)
    
    if is_active is not None:
        categories = [c for c in categories if c.is_active == is_active]
    
    return {
        "categories": [
            {
                "id": str(c.id),
                "name": c.name,
                "description": c.description,
                "display_order": c.display_order,
                "visibility": c.visibility.value,
                "is_active": c.is_active,
                "technology_id": str(c.technology_id),
            }
            for c in categories
        ],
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
    
    return {
        "id": str(category.id),
        "name": category.name,
        "description": category.description,
        "display_order": category.display_order,
        "visibility": category.visibility.value,
        "is_active": category.is_active,
        "technology_id": str(category.technology_id),
    }


@category_routes.put("/{category_id}", response_model=Dict[str, Any])
async def update_category(
    category_id: UUID,
    name: Optional[str] = None,
    description: Optional[str] = None,
    visibility: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """Update a category."""
    service = CategoryService()
    category = service.get_category(category_id)
    
    if category is None:
        raise NotFoundError("Category", str(category_id))
    
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if description is not None:
        update_data["description"] = description
    if visibility is not None:
        update_data["visibility"] = CategoryVisibility(visibility)
    if is_active is not None:
        update_data["is_active"] = is_active
    
    updated = service.update_category(category_id, **update_data)
    
    if updated is None:
        raise NotFoundError("Category", str(category_id))
    
    return {
        "id": str(updated.id),
        "name": updated.name,
        "description": updated.description,
        "visibility": updated.visibility.value,
        "is_active": updated.is_active,
    }


@category_routes.delete("/{category_id}")
async def archive_category(
    category_id: UUID,
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a category."""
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
    db: Session = Depends(get_db),
):
    """Restore an archived category."""
    service = CategoryService()
    restored = service.restore_category(category_id)
    
    if restored is None:
        raise NotFoundError("Category", str(category_id))
    
    return {
        "message": "Category restored successfully",
        "category_id": str(category_id),
    }