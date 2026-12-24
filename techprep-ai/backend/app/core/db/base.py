"""Base model for TechPrep AI application.
Provides common columns and methods for all SQLAlchemy models.
"""

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.session import Base


class BaseModel(Base):
    """Abstract declarative base with common columns and helper methods.

    Every concrete model inherits:
    - UUID primary key ``id`` (generated client-side)
    - ``created_at`` / ``updated_at`` timestamps (database defaults)
    """

    __abstract__ = True

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary of column values."""
        result = {}
        for column in self.__table__.columns:
            result[column.name] = getattr(self, column.name)
        return result

    def soft_delete(self) -> None:
        """Mark record as deleted (soft delete)."""
        if hasattr(self, 'is_active'):
            self.is_active = False
        if hasattr(self, 'archived_at'):
            self.archived_at = datetime.now(timezone.utc)

    def restore(self) -> None:
        """Restore a soft-deleted record."""
        if hasattr(self, 'is_active'):
            self.is_active = True
        if hasattr(self, 'archived_at'):
            self.archived_at = None
