"""Category repository for TechPrep AI application.
Provides database operations for Category model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models import Category, CategoryVisibility


class CategoryRepository:
    """Repository for Category database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, category_id: UUID) -> Optional[Category]:
        """Get a category by ID."""
        stmt = select(Category).where(Category.id == category_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_name(self, name: str, technology_id: UUID) -> Optional[Category]:
        """Get a category by name within a technology."""
        stmt = select(Category).where(
            Category.name == name,
            Category.technology_id == technology_id
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_technology(
        self, technology_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Category]:
        """Get all categories for a technology."""
        stmt = (
            select(Category)
            .where(Category.technology_id == technology_id)
            .order_by(Category.display_order, Category.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_active_by_technology(self, technology_id: UUID) -> List[Category]:
        """Get all active categories for a technology."""
        stmt = (
            select(Category)
            .where(
                Category.technology_id == technology_id,
                Category.is_active == True
            )
            .order_by(Category.display_order, Category.created_at.desc())
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        name: str,
        technology_id: UUID,
        description: Optional[str] = None,
        display_order: int = 0,
        visibility: CategoryVisibility = CategoryVisibility.GLOBAL,
    ) -> Category:
        """Create a new category."""
        category = Category(
            name=name,
            technology_id=technology_id,
            description=description,
            display_order=display_order,
            visibility=visibility,
        )
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def update(self, category_id: UUID, **kwargs) -> Optional[Category]:
        """Update a category."""
        category = self.get(category_id)
        if category is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(category, field) and value is not None:
                setattr(category, field, value)
        
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def delete(self, category_id: UUID) -> bool:
        """Delete a category."""
        category = self.get(category_id)
        if category is None:
            return False
        
        self.db.delete(category)
        self.db.commit()
        return True
    
    def archive(self, category_id: UUID) -> Optional[Category]:
        """Archive a category (soft delete)."""
        category = self.get(category_id)
        if category is None:
            return None
        
        category.is_active = False
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def restore(self, category_id: UUID) -> Optional[Category]:
        """Restore an archived category."""
        category = self.get(category_id)
        if category is None:
            return None
        
        category.is_active = True
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category