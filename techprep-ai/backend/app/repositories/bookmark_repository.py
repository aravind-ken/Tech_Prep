"""Bookmark repository for TechPrep AI application.
Provides database operations for Bookmark model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from app.models import Bookmark


class BookmarkRepository:
    """Repository for Bookmark database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, bookmark_id: UUID) -> Optional[Bookmark]:
        """Get a bookmark by ID."""
        stmt = select(Bookmark).where(Bookmark.id == bookmark_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_user_and_question(
        self, user_id: UUID, question_id: UUID
    ) -> Optional[Bookmark]:
        """Get a bookmark by user and question."""
        stmt = select(Bookmark).where(
            Bookmark.user_id == user_id,
            Bookmark.question_id == question_id
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_user(self, user_id: UUID) -> List[Bookmark]:
        """Get all bookmarks for a user."""
        stmt = select(Bookmark).where(
            Bookmark.user_id == user_id
        ).order_by(Bookmark.created_at.desc())
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_question(self, question_id: UUID) -> List[Bookmark]:
        """Get all bookmarks for a question."""
        stmt = select(Bookmark).where(
            Bookmark.question_id == question_id
        ).order_by(Bookmark.created_at.desc())
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(self, user_id: UUID, question_id: UUID) -> Bookmark:
        """Create a new bookmark."""
        bookmark = Bookmark(user_id=user_id, question_id=question_id)
        self.db.add(bookmark)
        self.db.commit()
        self.db.refresh(bookmark)
        return bookmark
    
    def delete(self, bookmark_id: UUID) -> bool:
        """Delete a bookmark."""
        bookmark = self.get(bookmark_id)
        if bookmark is None:
            return False
        
        self.db.delete(bookmark)
        self.db.commit()
        return True
    
    def delete_by_user_and_question(self, user_id: UUID, question_id: UUID) -> bool:
        """Delete a bookmark by user and question."""
        bookmark = self.get_by_user_and_question(user_id, question_id)
        if bookmark is None:
            return False
        
        self.db.delete(bookmark)
        self.db.commit()
        return True