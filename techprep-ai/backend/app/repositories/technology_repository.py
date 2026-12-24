"""Technology repository for TechPrep AI application.
Provides database operations for Technology model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models import Technology, TechnologyVisibility


class TechnologyRepository:
    """Repository for Technology database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, technology_id: UUID) -> Optional[Technology]:
        """Get a technology by ID."""
        stmt = select(Technology).where(Technology.id == technology_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_slug(self, slug: str) -> Optional[Technology]:
        """Get a technology by slug."""
        stmt = select(Technology).where(Technology.slug == slug)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_active(self, technology_id: UUID) -> Optional[Technology]:
        """Get an active technology by ID."""
        stmt = select(Technology).where(
            Technology.id == technology_id,
            Technology.is_active == True
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_public_technologies(self, skip: int = 0, limit: int = 100) -> List[Technology]:
        """Get all public/global technologies."""
        stmt = (
            select(Technology)
            .where(
                Technology.visibility == TechnologyVisibility.GLOBAL,
                Technology.is_active == True
            )
            .order_by(Technology.display_order, Technology.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_owner(self, owner_id: UUID, skip: int = 0, limit: int = 100) -> List[Technology]:
        """Get all technologies owned by a user."""
        stmt = (
            select(Technology)
            .where(
                Technology.owner_id == owner_id,
                Technology.is_active == True
            )
            .order_by(Technology.display_order, Technology.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Technology]:
        """Get all technologies with pagination."""
        stmt = select(Technology).offset(skip).limit(limit)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        name: str,
        slug: str,
        description: Optional[str] = None,
        icon: Optional[str] = None,
        colour: Optional[str] = None,
        display_order: int = 0,
        visibility: TechnologyVisibility = TechnologyVisibility.PRIVATE,
        owner_id: Optional[UUID] = None,
    ) -> Technology:
        """Create a new technology."""
        technology = Technology(
            name=name,
            slug=slug,
            description=description,
            icon=icon,
            colour=colour,
            display_order=display_order,
            visibility=visibility,
            owner_id=owner_id,
        )
        self.db.add(technology)
        self.db.commit()
        self.db.refresh(technology)
        return technology
    
    def update(self, technology_id: UUID, **kwargs) -> Optional[Technology]:
        """Update a technology."""
        technology = self.get(technology_id)
        if technology is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(technology, field) and value is not None:
                setattr(technology, field, value)
        
        self.db.add(technology)
        self.db.commit()
        self.db.refresh(technology)
        return technology
    
    def delete(self, technology_id: UUID) -> bool:
        """Delete a technology."""
        technology = self.get(technology_id)
        if technology is None:
            return False
        
        self.db.delete(technology)
        self.db.commit()
        return True
    
    def archive(self, technology_id: UUID) -> Optional[Technology]:
        """Archive a technology (soft delete)."""
        technology = self.get(technology_id)
        if technology is None:
            return None
        
        technology.is_active = False
        self.db.add(technology)
        self.db.commit()
        self.db.refresh(technology)
        return technology
    
    def restore(self, technology_id: UUID) -> Optional[Technology]:
        """Restore an archived technology."""
        technology = self.get(technology_id)
        if technology is None:
            return None
        
        technology.is_active = True
        self.db.add(technology)
        self.db.commit()
        self.db.refresh(technology)
        return technology