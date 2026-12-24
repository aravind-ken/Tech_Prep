"""Question repository for TechPrep AI application.
Provides database operations for Question model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_, and_

from app.models import Question, QuestionStatus, QuestionType, DifficultyLevel


class QuestionRepository:
    """Repository for Question database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, question_id: UUID) -> Optional[Question]:
        """Get a question by ID."""
        stmt = select(Question).where(Question.id == question_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_active(self, question_id: UUID) -> Optional[Question]:
        """Get an active question by ID."""
        stmt = select(Question).where(
            Question.id == question_id,
            Question.is_active == True
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_topic(
        self, topic_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Question]:
        """Get all questions for a topic."""
        stmt = (
            select(Question)
            .where(Question.topic_id == topic_id)
            .order_by(Question.display_order, Question.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_global_published(self, skip: int = 0, limit: int = 100) -> List[Question]:
        """Get all globally published questions."""
        stmt = (
            select(Question)
            .where(
                Question.visibility == "global",
                Question.status == QuestionStatus.PUBLISHED,
                Question.is_active == True
            )
            .order_by(Question.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_creator(self, user_id: UUID) -> List[Question]:
        """Get all questions created by a user."""
        stmt = (
            select(Question)
            .where(Question.created_by == user_id)
            .order_by(Question.created_at.desc())
        )
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def search(
        self,
        query: str,
        technology_id: Optional[UUID] = None,
        category_id: Optional[UUID] = None,
        difficulty: Optional[DifficultyLevel] = None,
        question_type: Optional[QuestionType] = None,
        status: Optional[QuestionStatus] = None,
        visibility: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Question]:
        """Search questions with various filters."""
        stmt = select(Question).where(
            Question.question.ilike(f"%{query}%")
        )
        
        if technology_id:
            stmt = stmt.where(
                Question.topic.has(
                    Topic.category.has(
                        Category.technology_id == technology_id
                    )
                )
            )
        
        if category_id:
            stmt = stmt.where(
                Question.topic.has(Topic.category_id == category_id)
            )
        
        if difficulty:
            stmt = stmt.where(Question.difficulty == difficulty)
        
        if question_type:
            stmt = stmt.where(Question.question_type == question_type)
        
        if status:
            stmt = stmt.where(Question.status == status)
        
        if visibility:
            stmt = stmt.where(Question.visibility == visibility)
        
        stmt = stmt.order_by(Question.created_at.desc()).offset(skip).limit(limit)
        
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        topic_id: UUID,
        question: str,
        short_answer: Optional[str] = None,
        detailed_answer: Optional[str] = None,
        practical_example: Optional[str] = None,
        real_world_use_case: Optional[str] = None,
        common_mistakes: Optional[str] = None,
        difficulty: DifficultyLevel = DifficultyLevel.BEGINNER,
        question_type: QuestionType = QuestionType.THEORETICAL,
        experience_level: Optional[str] = None,
        estimated_reading_minutes: int = 5,
        status: QuestionStatus = QuestionStatus.DRAFT,
        is_frequently_asked: bool = False,
        visibility: str = "global",
        created_by: Optional[UUID] = None,
    ) -> Question:
        """Create a new question."""
        question_obj = Question(
            topic_id=topic_id,
            question=question,
            short_answer=short_answer,
            detailed_answer=detailed_answer,
            practical_example=practical_example,
            real_world_use_case=real_world_use_case,
            common_mistakes=common_mistakes,
            difficulty=difficulty,
            question_type=question_type,
            experience_level=experience_level,
            estimated_reading_minutes=estimated_reading_minutes,
            status=status,
            is_frequently_asked=is_frequently_asked,
            visibility=visibility,
            created_by=created_by,
        )
        self.db.add(question_obj)
        self.db.commit()
        self.db.refresh(question_obj)
        return question_obj
    
    def update(self, question_id: UUID, **kwargs) -> Optional[Question]:
        """Update a question."""
        question = self.get(question_id)
        if question is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(question, field) and value is not None:
                setattr(question, field, value)
        
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question
    
    def delete(self, question_id: UUID) -> bool:
        """Delete a question."""
        question = self.get(question_id)
        if question is None:
            return False
        
        self.db.delete(question)
        self.db.commit()
        return True
    
    def archive(self, question_id: UUID) -> Optional[Question]:
        """Archive a question (soft delete)."""
        question = self.get(question_id)
        if question is None:
            return None
        
        question.is_active = False
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question
    
    def restore(self, question_id: UUID) -> Optional[Question]:
        """Restore an archived question."""
        question = self.get(question_id)
        if question is None:
            return None
        
        question.is_active = True
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question
    
    def toggle_frequently_asked(self, question_id: UUID) -> Optional[Question]:
        """Toggle the frequently asked flag."""
        question = self.get(question_id)
        if question is None:
            return None
        
        question.is_frequently_asked = not question.is_frequently_asked
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question


# Import for search function
from app.models import Category, Topic