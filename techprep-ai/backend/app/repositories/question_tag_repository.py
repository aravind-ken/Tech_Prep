"""Question Tag repository for TechPrep AI application.
Provides database operations for QuestionTag junction model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from app.models import QuestionTag, Tag


class QuestionTagRepository:
    """Repository for QuestionTag database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, question_id: UUID, tag_id: UUID) -> Optional[QuestionTag]:
        """Get a question-tag relationship by IDs."""
        stmt = select(QuestionTag).where(
            QuestionTag.question_id == question_id,
            QuestionTag.tag_id == tag_id
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_question(self, question_id: UUID) -> List[QuestionTag]:
        """Get all tags for a question."""
        stmt = select(QuestionTag).where(
            QuestionTag.question_id == question_id
        ).order_by(QuestionTag.display_order)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_tag(self, tag_id: UUID) -> List[QuestionTag]:
        """Get all questions for a tag."""
        stmt = select(QuestionTag).where(
            QuestionTag.tag_id == tag_id
        ).order_by(QuestionTag.display_order)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_tags_for_question(self, question_id: UUID) -> List[Tag]:
        """Get all tags for a question as Tag objects."""
        stmt = (
            select(Tag)
            .join(QuestionTag, Tag.id == QuestionTag.tag_id)
            .where(
                QuestionTag.question_id == question_id,
                Tag.is_active == True
            )
            .order_by(Tag.name)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(self, question_id: UUID, tag_id: UUID, display_order: int = 0) -> QuestionTag:
        """Create a question-tag relationship."""
        question_tag = QuestionTag(
            question_id=question_id,
            tag_id=tag_id,
            display_order=display_order
        )
        self.db.add(question_tag)
        self.db.commit()
        self.db.refresh(question_tag)
        return question_tag
    
    def delete(self, question_id: UUID, tag_id: UUID) -> bool:
        """Delete a question-tag relationship."""
        question_tag = self.get(question_id, tag_id)
        if question_tag is None:
            return False
        
        self.db.delete(question_tag)
        self.db.commit()
        return True
    
    def delete_all_for_question(self, question_id: UUID) -> int:
        """Delete all tags for a question."""
        stmt = select(QuestionTag).where(QuestionTag.question_id == question_id)
        result = self.db.execute(stmt)
        question_tags = result.scalars().all()
        
        count = 0
        for qt in question_tags:
            self.db.delete(qt)
            count += 1
        
        self.db.commit()
        return count