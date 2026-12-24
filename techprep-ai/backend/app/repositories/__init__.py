"""
Repositories for TechPrep AI application.
Data access layer that abstracts database operations from business logic.
Follows the Repository pattern for clean separation of concerns.
"""

from typing import Any, Dict, List, Optional, TypeVar
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_, func

from app.core.db.session import SessionLocal
from app.core.db.base import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseRepository:
    """Base repository with common CRUD operations."""
    
    def __init__(self, model: type[T], db: Session):
        self.model = model
        self.db = db
    
    def get_by_id(self, id: UUID) -> Optional[T]:
        """Get a record by its UUID primary key."""
        statement = select(self.model).where(self.model.id == id)
        result = self.db.execute(statement)
        return result.scalar_one_or_none()
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[T]:
        """Get all records with optional filtering and pagination."""
        statement = select(self.model)
        
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field):
                    statement = statement.where(
                        getattr(self.model, field) == value
                    )
        
        statement = statement.offset(skip).limit(limit)
        statement = statement.order_by(self.model.created_at.desc())
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def create(self, **kwargs) -> T:
        """Create a new record."""
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.flush()
        return instance
    
    def update(self, id: UUID, **kwargs) -> Optional[T]:
        """Update a record by ID."""
        instance = self.get_by_id(id)
        if instance is None:
            return None
        
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        
        self.db.flush()
        return instance
    
    def delete(self, id: UUID) -> bool:
        """Soft-delete a record by ID (set is_active to False)."""
        instance = self.get_by_id(id)
        if instance is None:
            return False
        
        instance.soft_delete()
        self.db.flush()
        return True
    
    def hard_delete(self, id: UUID) -> bool:
        """Hard-delete a record from the database."""
        instance = self.get_by_id(id)
        if instance is None:
            return False
        
        self.db.delete(instance)
        self.db.flush()
        return True