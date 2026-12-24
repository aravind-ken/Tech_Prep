"""
Base model for TechPrep AI SQLAlchemy models.
Provides common columns and utilities for all models.
"""

from sqlalchemy import (
    Column,
    DateTime,
    func,
    Uuid,
    Text,
    Boolean,
    Integer,
    String,
    UniqueConstraint,
    Index,
)
from sqlalchemy.sql import expression
from typing import Any, Optional


class BaseModel(Base):
    """
    Base model providing common fields for all database tables.
    Includes audit timestamps, UUID primary key, and soft-delete support.
    """
    
    __abstract__ = True
    
    # Primary key
    id = Column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=expression.literal_column("gen_random_uuid()"),
        unique=True,
        nullable=False,
    )
    
    # Audit timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
    # Soft delete / archive fields
    is_active = Column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    archived_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Active filter - exclude inactive records by default
    @staticmethod
    def is_active_filter() -> Any:
        """Return filter clause for active records only."""
        return BaseModel.is_active == True
    
    def soft_delete(self) -> None:
        """Soft-delete the record by setting is_active to False and setting archived_at."""
        self.is_active = False
        self.archived_at = func.now()
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert model instance to dictionary representation."""
        result = {
            "id": str(self.id) if self.id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active,
        }
        if include_sensitive:
            result["archived_at"] = self.archived_at.isoformat() if self.archived_at else None
        return result


# Common indexes for frequently queried fields
def apply_common_indexes(model_class):
    """Apply common indexes to a model class."""
    # This function can be used in model definitions to add indexes
    pass


# Import necessary SQL functions
from sqlalchemy import event