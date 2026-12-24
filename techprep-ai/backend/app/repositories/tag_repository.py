"""Tag repository for TechPrep AI application.
Provides database operations for Tag model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models import Tag


class TagRepository:
    """Repository for Tag database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, tag_id: UUID) -> Optional[Tag]:
        """Get a tag by ID."""
        stmt = select(Tag).where(Tag.id == tag_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_slug(self, slug: str) -> Optional[Tag]:
        """Get a tag by slug."""
        stmt = select(Tag).where(Tag.slug == slug)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_name(self, name: str) -> Optional[Tag]:
        """Get a tag by name."""
        stmt = select(Tag).where(Tag.name == name)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_global_tags(self, skip: int = 0, limit: int = 100) -> List[Tag]:
        """Get all global (shared) tags."""
        stmt = (
            select(Tag)
            .where(
                Tag.owner_id.is_(None),
                Tag.is_active == True
            )
            .order_by(Tag.name)
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_user(self, user_id: UUID, skip: int = 0, limit: int = 100) -> List[Tag]:
        """Get all tags for a user."""
        stmt = (
            select(Tag)
            .where(Tag.owner_id == user_id)
            .order_by(Tag.name)
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Tag]:
        """Get all tags."""
        stmt = select(Tag).order_by(Tag.name).offset(skip).limit(limit)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        name: str,
        slug: str,
        owner_id: Optional[UUID] = None,
    ) -> Tag:
        """Create a new tag."""
        tag = Tag(name=name, slug=slug, owner_id=owner_id)
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def update(self, tag_id: UUID, **kwargs) -> Optional[Tag]:
        """Update a tag."""
        tag = self.get(tag_id)
        if tag is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(tag, field) and value is not None:
                setattr(tag, field, value)
        
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def delete(self, tag_id: UUID) -> bool:
        """Soft delete a tag."""
        tag = self.get(tag_id)
        if tag is None:
            return False
        
        tag.is_active = False
        self.db.add(tag)
        self.db.commit()
        return True
    
    def hard_delete(self, tag_id: UUID) -> bool:
        """Hard delete a tag."""
        tag = self.get(tag_id)
        if tag is None:
            return False
        
        self.db.delete(tag)
        self.db.commit()
        return True