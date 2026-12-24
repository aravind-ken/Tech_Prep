"""Topic repository for TechPrep AI application.
Provides database operations for Topic model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models import Topic


class TopicRepository:
    """Repository for Topic database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, topic_id: UUID) -> Optional[Topic]:
        """Get a topic by ID."""
        stmt = select(Topic).where(Topic.id == topic_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_name(self, name: str, category_id: UUID) -> Optional[Topic]:
        """Get a topic by name within a category."""
        stmt = select(Topic).where(
            Topic.name == name,
            Topic.category_id == category_id
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_category(
        self, category_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Topic]:
        """Get all topics for a category."""
        stmt = (
            select(Topic)
            .where(Topic.category_id == category_id)
            .order_by(Topic.display_order, Topic.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_active_by_category(self, category_id: UUID) -> List[Topic]:
        """Get all active topics for a category."""
        stmt = (
            select(Topic)
            .where(
                Topic.category_id == category_id,
                Topic.is_active == True
            )
            .order_by(Topic.display_order, Topic.created_at.desc())
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
        display_order: int = 0,
    ) -> Topic:
        """Create a new topic."""
        topic = Topic(
            name=name,
            category_id=category_id,
            description=description,
            display_order=display_order,
        )
        self.db.add(topic)
        self.db.commit()
        self.db.refresh(topic)
        return topic
    
    def update(self, topic_id: UUID, **kwargs) -> Optional[Topic]:
        """Update a topic."""
        topic = self.get(topic_id)
        if topic is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(topic, field) and value is not None:
                setattr(topic, field, value)
        
        self.db.add(topic)
        self.db.commit()
        self.db.refresh(topic)
        return topic
    
    def delete(self, topic_id: UUID) -> bool:
        """Delete a topic."""
        topic = self.get(topic_id)
        if topic is None:
            return False
        
        self.db.delete(topic)
        self.db.commit()
        return True
    
    def archive(self, topic_id: UUID) -> Optional[Topic]:
        """Archive a topic (soft delete)."""
        topic = self.get(topic_id)
        if topic is None:
            return None
        
        topic.is_active = False
        self.db.add(topic)
        self.db.commit()
        self.db.refresh(topic)
        return topic
    
    def restore(self, topic_id: UUID) -> Optional[Topic]:
        """Restore an archived topic."""
        topic = self.get(topic_id)
        if topic is None:
            return None
        
        topic.is_active = True
        self.db.add(topic)
        self.db.commit()
        self.db.refresh(topic)
        return topic