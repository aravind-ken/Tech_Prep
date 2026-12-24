"""Technology endpoints for TechPrep AI.
CRUD operations for technologies (Python, AI Engineer, etc.).
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any, List

from app.core.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models import User, Technology, TechnologyVisibility, UserRole
from app.schemas import TechnologyCreate, TechnologyRead
from app.services import TechnologyService

technology_routes = APIRouter(prefix="/technologies", tags=["Technologies"])


@technology_routes.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_technology(
    name: str,
    slug: str,
    description: Optional[str] = None,
    icon: Optional[str] = None,
    colour: Optional[str] = None,
    visibility: str = "global",
    is_active: bool = True,
    db: Session = Depends(get_db),
):
    """Create a new technology."""
    service = TechnologyService()
    technology = service.create_technology(
        name=name,
        slug=slug,
        description=description,
        icon=icon,
        colour=colour,
        visibility=TechnologyVisibility(visibility),
        is_active=is_active,
    )
    
    return {
        "id": str(technology.id),
        "name": technology.name,
        "slug": technology.slug,
        "description": technology.description,
        "icon": technology.icon,
        "colour": technology.colour,
        "visibility": technology.visibility.value,
        "is_active": technology.is_active,
    }


@technology_routes.get("/", response_model=Dict[str, Any])
async def list_technologies(
    visibility: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """List technologies with optional filtering."""
    service = TechnologyService()
    
    tech_visibility = TechnologyVisibility(visibility) if visibility else None
    technologies = service.get_all_technologies(
        visibility=tech_visibility,
        is_active=is_active if is_active is not None else True,
    )
    
    return {
        "technologies": [
            {
                "id": str(t.id),
                "name": t.name,
                "slug": t.slug,
                "description": t.description,
                "icon": t.icon,
                "colour": t.colour,
                "visibility": t.visibility.value,
                "is_active": t.is_active,
            }
            for t in technologies
        ],
        "total": len(technologies),
    }


@technology_routes.get("/global", response_model=Dict[str, Any])
async def list_global_technologies(db: Session = Depends(get_db)):
    """List all global technologies."""
    service = TechnologyService()
    technologies = service.get_global_technologies()
    
    return {
        "technologies": [
            {
                "id": str(t.id),
                "name": t.name,
                "slug": t.slug,
                "description": t.description,
                "icon": t.icon,
                "colour": t.colour,
                "is_active": t.is_active,
            }
            for t in technologies
        ],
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
    
    return {
        "id": str(technology.id),
        "name": technology.name,
        "slug": technology.slug,
        "description": technology.description,
        "icon": technology.icon,
        "colour": technology.colour,
        "visibility": technology.visibility.value,
        "is_active": technology.is_active,
        "owner_id": str(technology.owner_id) if technology.owner_id else None,
    }


@technology_routes.put("/{technology_id}", response_model=Dict[str, Any])
async def update_technology(
    technology_id: UUID,
    name: Optional[str] = None,
    description: Optional[str] = None,
    visibility: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """Update a technology."""
    service = TechnologyService()
    technology = service.get_technology(technology_id)
    
    if technology is None:
        raise NotFoundError("Technology", str(technology_id))
    
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if description is not None:
        update_data["description"] = description
    if visibility is not None:
        update_data["visibility"] = TechnologyVisibility(visibility)
    if is_active is not None:
        update_data["is_active"] = is_active
    
    updated = service.update_technology(technology_id, **update_data)
    
    if updated is None:
        raise NotFoundError("Technology", str(technology_id))
    
    return {
        "id": str(updated.id),
        "name": updated.name,
        "slug": updated.slug,
        "description": updated.description,
        "visibility": updated.visibility.value,
        "is_active": updated.is_active,
    }


@technology_routes.delete("/{technology_id}")
async def archive_technology(
    technology_id: UUID,
    db: Session = Depends(get_db),
):
    """Archive (soft delete) a technology."""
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
    db: Session = Depends(get_db),
):
    """Restore an archived technology."""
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
    db: Session = Depends(get_db),
):
    """Activate a technology."""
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