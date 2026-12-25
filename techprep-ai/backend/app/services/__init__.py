"""
Services for TechPrep AI application.
Business logic layer that coordinates between repositories and API endpoints.
Provides transaction management and orchestrates multi-table operations.
"""

from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_, func, exists

from app.core.db.session import SessionLocal
from app.core.db.base import BaseModel
from app.models import (
    User,
    Technology,
    TechnologyVisibility,
    Category,
    CategoryVisibility,
    Topic,
    Question,
    DifficultyLevel,
    QuestionType,
    QuestionStatus,
    QuestionProgressStatus,
    PracticeSessionType,
    PracticeSessionStatus,
    PracticeSession,
    QuestionProgress,
    Bookmark,
    UserNote,
    QuestionTag,
    QuestionCodeExample,
    QuestionFollowup,
    QuestionReference,
    PracticeAnswer,
    Tag,
    AuditLog,
)

from app.core.exceptions import (
    TechPrepAPIError,
    NotFoundError,
    BadRequestError,
    ConflictError,
    ForbiddenError,
    DatabaseError,
)
from app.core.logging import AuditLogger

import json


class BaseService:
    """Base service with common functionality."""
    
    def __init__(self, repository=None):
        self.db: Session = SessionLocal()
        if repository is not None:
            # Accept either a repository class or an instance. Repositories need
            # the service's session so all operations share one transaction.
            if isinstance(repository, type):
                repository = repository(self.db)
            elif getattr(repository, "db", None) is None:
                repository.db = self.db
            if not hasattr(repository, "get_by_id") and hasattr(repository, "get"):
                repository.get_by_id = repository.get
        self.repository = repository
    
    def __del__(self):
        """Ensure session is closed."""
        db = getattr(self, "db", None)
        if db is not None:
            db.close()
    
    def _commit(self) -> None:
        """Commit the current transaction."""
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
    
    def _rollback(self) -> None:
        """Rollback the current transaction."""
        self.db.rollback()
    
    def _execute_in_transaction(self, operation_func) -> Any:
        """
        Execute a database operation within a transaction.
        
        Args:
            operation_func: Function that performs database operations
            
        Returns:
            Result of the operation function
        """
        try:
            result = operation_func(self.db)
            self._commit()
            if result is not None and isinstance(result, BaseModel):
                try:
                    self.db.refresh(result)
                except Exception:
                    pass
            return result
        except TechPrepAPIError:
            self._rollback()
            raise
        except Exception:
            self._rollback()
            raise DatabaseError(
                detail="Database operation failed during transaction"
            )



class TechnologyService(BaseService):
    """Service for technology operations."""
    
    def __init__(self):
        from app.repositories.technology_repository import TechnologyRepository
        super().__init__(TechnologyRepository)
    
    def create_technology(
        self,
        name: str,
        slug: str,
        description: Optional[str] = None,
        icon: Optional[str] = None,
        colour: Optional[str] = None,
        visibility: TechnologyVisibility = TechnologyVisibility.PRIVATE,
        owner_id: Optional[UUID] = None,
        is_active: bool = True,
    ) -> Technology:
        """Create a new technology."""
        
        def operation(db: Session) -> Technology:
            # Check for duplicate name within ownership scope
            stmt = select(Technology).where(
                Technology.name == name,
                or_(Technology.owner_id == owner_id, Technology.owner_id.is_(None))
            )
            # For global technologies, ensure no duplicate name
            if owner_id is None:
                stmt = select(Technology).where(Technology.name == name)
            
            existing = db.execute(stmt).scalar_one_or_none()
            if existing:
                raise ConflictError(
                    detail=f"Technology '{name}' already exists"
                )
            
            technology = Technology(
                name=name,
                slug=slug,
                description=description,
                icon=icon,
                colour=colour,
                visibility=visibility,
                owner_id=owner_id,
                is_active=is_active,
            )
            db.add(technology)
            return technology
        
        return self._execute_in_transaction(operation)
    
    def get_technology(self, technology_id: UUID) -> Technology:
        """Get a technology by ID."""
        return self.repository.get_by_id(technology_id)
    
    def get_all_technologies(
        self,
        skip: int = 0,
        limit: int = 100,
        visibility: Optional[TechnologyVisibility] = None,
        is_active: Optional[bool] = True,
    ) -> List[Technology]:
        """Get all technologies with optional filtering."""
        statement = select(Technology)
        
        if visibility is not None:
            statement = statement.where(Technology.visibility == visibility)
        
        if is_active is not None:
            statement = statement.where(Technology.is_active == is_active)
        
        statement = statement.order_by(
            Technology.display_order, Technology.name
        ).offset(skip).limit(limit)
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_global_technologies(self) -> List[Technology]:
        """Get all global technologies."""
        return self.get_all_technologies(visibility=TechnologyVisibility.GLOBAL)
    
    def get_private_technologies(self, user_id: UUID) -> List[Technology]:
        """Get private technologies for a specific user."""
        return self.get_all_technologies(
            visibility=TechnologyVisibility.PRIVATE,
            is_active=True,
        )
    
    def update_technology(
        self,
        technology_id: UUID,
        **kwargs: Any,
    ) -> Optional[Technology]:
        """Update a technology."""
        return self.repository.update(technology_id, **kwargs)
    
    def archive_technology(self, technology_id: UUID) -> Optional[Technology]:
        """Archive a technology (soft delete)."""
        technology = self.get_technology(technology_id)
        if technology is None:
            return None
        
        def operation(db: Session) -> Technology:
            # Archive the technology
            technology.is_active = False
            technology.archived_at = func.now()
            db.add(technology)
            
            # Archive related categories and questions
            for category in technology.categories:
                category.is_active = False
                db.add(category)
                
                for topic in category.topics:
                    topic.is_active = False
                    db.add(topic)
                    
                    # Archive questions in this topic
                    for question in topic.questions:
                        question.is_active = False
                        question.archived_at = func.now()
                        db.add(question)
            
            return technology
        
        return self._execute_in_transaction(operation)
    
    def restore_technology(self, technology_id: UUID) -> Optional[Technology]:
        """Restore an archived technology."""
        technology = self.get_technology(technology_id)
        if technology is None:
            return None
        
        def operation(db: Session) -> Technology:
            technology.is_active = True
            technology.archived_at = None
            db.add(technology)
            
            # Restore related categories
            for category in technology.categories:
                if not category.is_active:
                    category.is_active = True
                    db.add(category)
                    
                    # Restore topics
                    for topic in category.topics:
                        if not topic.is_active:
                            topic.is_active = True
                            db.add(topic)
                            
                            # Restore questions
                            for question in topic.questions:
                                if not question.is_active:
                                    question.is_active = True
                                    question.archived_at = None
                                    db.add(question)
            
            return technology
        
        return self._execute_in_transaction(operation)


class CategoryService(BaseService):
    """Service for category operations."""
    
    def __init__(self):
        from app.repositories.category_repository import CategoryRepository
        super().__init__(CategoryRepository)
    
    def create_category(
        self,
        name: str,
        technology_id: UUID,
        description: Optional[str] = None,
        visibility: CategoryVisibility = CategoryVisibility.GLOBAL,
        is_active: bool = True,
    ) -> Category:
        """Create a new category."""
        
        def operation(db: Session) -> Category:
            # Check for duplicate name within technology
            existing = (
                db.execute(
                    select(Category).where(
                        Category.name == name,
                        Category.technology_id == technology_id,
                    )
                )
                .scalar_one_or_none()
            )
            if existing:
                raise ConflictError(
                    detail=f"Category '{name}' already exists in this technology"
                )
            
            category = Category(
                name=name,
                technology_id=technology_id,
                description=description,
                visibility=visibility,
                is_active=is_active,
            )
            db.add(category)
            return category
        
        return self._execute_in_transaction(operation)
    
    def get_category(self, category_id: UUID) -> Category:
        """Get a category by ID."""
        return self.repository.get_by_id(category_id)
    
    def get_all_categories(
        self,
        technology_id: Optional[UUID] = None,
        is_active: Optional[bool] = True,
    ) -> List[Category]:
        """Get all categories with optional filtering."""
        statement = select(Category)
        if technology_id is not None:
            statement = statement.where(Category.technology_id == technology_id)
        if is_active is not None:
            statement = statement.where(Category.is_active == is_active)
        statement = statement.order_by(Category.display_order, Category.name)
        return self.db.execute(statement).scalars().all()

    def get_categories_by_technology(
        self, technology_id: UUID
    ) -> List[Category]:
        """Get all categories for a technology."""
        return self.get_all_categories(technology_id=technology_id, is_active=True)
    
    def update_category(
        self, category_id: UUID, **kwargs: Any
    ) -> Optional[Category]:
        """Update a category."""
        return self.repository.update(category_id, **kwargs)
    
    def archive_category(self, category_id: UUID) -> Optional[Category]:
        """Archive a category and its related topics and questions."""
        category = self.get_category(category_id)
        if category is None:
            return None
        
        def operation(db: Session) -> Category:
            category.is_active = False
            db.add(category)
            
            # Archive related topics and questions
            for topic in category.topics:
                topic.is_active = False
                db.add(topic)
                
                for question in topic.questions:
                    question.is_active = False
                    question.archived_at = func.now()
                    db.add(question)
            
            return category
        
        return self._execute_in_transaction(operation)
    
    def restore_category(self, category_id: UUID) -> Optional[Category]:
        """Restore an archived category."""
        category = self.get_category(category_id)
        if category is None:
            return None
        
        def operation(db: Session) -> Category:
            category.is_active = True
            db.add(category)
            
            # Restore topics
            for topic in category.topics:
                if not topic.is_active:
                    topic.is_active = True
                    db.add(topic)
                    
                    # Restore questions
                    for question in topic.questions:
                        if not question.is_active:
                            question.is_active = True
                            question.archived_at = None
                            db.add(question)
            
            return category
        
        return self._execute_in_transaction(operation)


class TopicService(BaseService):
    """Service for topic operations."""
    
    def __init__(self):
        from app.repositories.topic_repository import TopicRepository
        super().__init__(TopicRepository)
    
    def create_topic(
        self,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
        is_active: bool = True,
    ) -> Topic:
        """Create a new topic."""
        
        def operation(db: Session) -> Topic:
            # Check for duplicate name within category
            existing = (
                db.execute(
                    select(Topic).where(
                        Topic.name == name,
                        Topic.category_id == category_id,
                    )
                )
                .scalar_one_or_none()
            )
            if existing:
                raise ConflictError(
                    detail=f"Topic '{name}' already exists in this category"
                )
            
            topic = Topic(
                name=name,
                category_id=category_id,
                description=description,
                is_active=is_active,
            )
            db.add(topic)
            return topic
        
        return self._execute_in_transaction(operation)
    
    def get_topic(self, topic_id: UUID) -> Topic:
        """Get a topic by ID."""
        return self.repository.get_by_id(topic_id)
    
    def get_all_topics(
        self,
        category_id: Optional[UUID] = None,
        technology_id: Optional[UUID] = None,
        is_active: Optional[bool] = True,
    ) -> List[Topic]:
        """Get all topics with optional filtering."""
        statement = select(Topic)
        if technology_id is not None:
            statement = statement.join(Category, Topic.category_id == Category.id).where(
                Category.technology_id == technology_id
            )
        if category_id is not None:
            statement = statement.where(Topic.category_id == category_id)
        if is_active is not None:
            statement = statement.where(Topic.is_active == is_active)
        statement = statement.order_by(Topic.display_order, Topic.name)
        return self.db.execute(statement).scalars().all()

    def get_topics_by_category(
        self, category_id: UUID
    ) -> List[Topic]:
        """Get all topics for a category."""
        return self.get_all_topics(category_id=category_id, is_active=True)
    
    def update_topic(
        self, topic_id: UUID, **kwargs: Any
    ) -> Optional[Topic]:
        """Update a topic."""
        return self.repository.update(topic_id, **kwargs)
    
    def archive_topic(self, topic_id: UUID) -> Optional[Topic]:
        """Archive a topic and its related questions."""
        topic = self.get_topic(topic_id)
        if topic is None:
            return None
        
        def operation(db: Session) -> Topic:
            topic.is_active = False
            db.add(topic)
            
            # Archive related questions
            for question in topic.questions:
                question.is_active = False
                question.archived_at = func.now()
                db.add(question)
            
            return topic
        
        return self._execute_in_transaction(operation)
    
    def restore_topic(self, topic_id: UUID) -> Optional[Topic]:
        """Restore an archived topic."""
        topic = self.get_topic(topic_id)
        if topic is None:
            return None
        
        def operation(db: Session) -> Topic:
            topic.is_active = True
            db.add(topic)
            
            # Restore questions
            for question in topic.questions:
                if not question.is_active:
                    question.is_active = True
                    question.archived_at = None
                    db.add(question)
            
            return topic
        
        return self._execute_in_transaction(operation)


class QuestionService(BaseService):
    """Service for question operations."""
    
    def __init__(self):
        from app.repositories.question_repository import QuestionRepository
        super().__init__(QuestionRepository)
    
    def create_question(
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
        
        def operation(db: Session) -> Question:
            # Check for duplicate question within same topic
            existing = (
                db.execute(
                    select(Question).where(
                        Question.question == question,
                        Question.topic_id == topic_id,
                    )
                )
                .scalar_one_or_none()
            )
            if existing:
                raise ConflictError(
                    detail=f"Question already exists in topic '{topic_id}'"
                )
            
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
            db.add(question_obj)
            return question_obj
        
        return self._execute_in_transaction(operation)
    
    def get_question(self, question_id: UUID) -> Question:
        """Get a question by ID."""
        return self.repository.get_by_id(question_id)
    
    def get_all_questions(
        self,
        technology_id: Optional[UUID] = None,
        category_id: Optional[UUID] = None,
        topic_id: Optional[UUID] = None,
        difficulty: Optional[DifficultyLevel] = None,
        question_type: Optional[QuestionType] = None,
        status: Optional[QuestionStatus] = None,
        visibility: Optional[str] = None,
        search: Optional[str] = None,
        is_active: Optional[bool] = True,
        skip: int = 0,
        limit: int = 20,
    ) -> List[Question]:
        """Get all questions with optional filtering and pagination."""
        statement = select(Question)
        if technology_id is not None or category_id is not None:
            statement = statement.join(Topic, Question.topic_id == Topic.id)
            if category_id is not None:
                statement = statement.where(Topic.category_id == category_id)
            if technology_id is not None:
                statement = statement.join(Category, Topic.category_id == Category.id).where(
                    Category.technology_id == technology_id
                )
        if topic_id is not None:
            statement = statement.where(Question.topic_id == topic_id)
        if difficulty is not None:
            statement = statement.where(Question.difficulty == difficulty)
        if question_type is not None:
            statement = statement.where(Question.question_type == question_type)
        if status is not None:
            statement = statement.where(Question.status == status)
        if visibility is not None:
            statement = statement.where(Question.visibility == visibility)
        if search:
            like = f"%{search.strip()}%"
            statement = statement.where(
                or_(
                    Question.question.ilike(like),
                    Question.short_answer.ilike(like),
                    Question.detailed_answer.ilike(like),
                )
            )
        if is_active is not None:
            statement = statement.where(Question.is_active == is_active)
        statement = statement.order_by(Question.display_order, Question.created_at.desc()).offset(skip).limit(limit)
        return self.db.execute(statement).scalars().all()

    def get_questions_by_topic(
        self, topic_id: UUID
    ) -> List[Question]:
        """Get all questions for a topic."""
        return self.get_all_questions(topic_id=topic_id, is_active=True)
    
    def get_questions_by_difficulty(
        self,
        difficulty: DifficultyLevel,
        visibility: str = "global",
    ) -> List[Question]:
        """Get questions by difficulty level."""
        statement = select(Question).where(
            Question.difficulty == difficulty,
            Question.visibility == visibility,
            Question.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_global_questions(self) -> List[Question]:
        """Get all globally published questions."""
        statement = select(Question).where(
            Question.visibility == "global",
            Question.status == QuestionStatus.PUBLISHED,
            Question.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_personal_questions(self, user_id: UUID) -> List[Question]:
        """Get personal questions for a user."""
        statement = select(Question).where(
            Question.created_by == user_id,
            Question.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def update_question(
        self, question_id: UUID, **kwargs: Any
    ) -> Optional[Question]:
        """Update a question."""
        return self.repository.update(question_id, **kwargs)
    
    def archive_question(self, question_id: UUID) -> Optional[Question]:
        """Archive a question."""
        question = self.get_question(question_id)
        if question is None:
            return None
        
        def operation(db: Session) -> Question:
            question.is_active = False
            question.archived_at = func.now()
            db.add(question)
            return question
        
        return self._execute_in_transaction(operation)
    
    def restore_question(self, question_id: UUID) -> Optional[Question]:
        """Restore an archived question."""
        question = self.get_question(question_id)
        if question is None:
            return None
        
        def operation(db: Session) -> Question:
            question.is_active = True
            question.archived_at = None
            db.add(question)
            return question
        
        return self._execute_in_transaction(operation)
    
    def toggle_frequently_asked(self, question_id: UUID) -> Optional[Question]:
        """Toggle the frequently asked flag on a question."""
        question = self.get_question(question_id)
        if question is None:
            return None
        
        def operation(db: Session) -> Question:
            question.is_frequently_asked = not question.is_frequently_asked
            db.add(question)
            return question
        
        return self._execute_in_transaction(operation)


class TagService(BaseService):
    """Service for tag operations."""
    
    def __init__(self):
        from app.repositories.tag_repository import TagRepository
        super().__init__(TagRepository)
    
    def create_tag(
        self,
        name: str,
        slug: str,
        owner_id: Optional[UUID] = None,
    ) -> Tag:
        """Create a new tag."""
        
        def operation(db: Session) -> Tag:
            # Check for duplicate tag name within ownership scope
            existing = (
                db.execute(
                    select(Tag).where(
                        Tag.name == name,
                        or_(Tag.owner_id == owner_id, Tag.owner_id.is_(None)),
                    )
                )
                .scalar_one_or_none()
            )
            if existing:
                raise ConflictError(
                    detail=f"Tag '{name}' already exists"
                )
            
            tag = Tag(
                name=name,
                slug=slug,
                owner_id=owner_id,
            )
            db.add(tag)
            return tag
        
        return self._execute_in_transaction(operation)
    
    def get_tag(self, tag_id: UUID) -> Tag:
        """Get a tag by ID."""
        return self.repository.get_by_id(tag_id)
    
    def get_tag_by_slug(self, slug: str) -> Optional[Tag]:
        """Get a tag by slug."""
        statement = select(Tag).where(Tag.slug == slug)
        result = self.db.execute(statement)
        return result.scalar_one_or_none()
    
    def get_tags_by_user(self, user_id: UUID) -> List[Tag]:
        """Get all tags for a user."""
        statement = select(Tag).where(
            Tag.owner_id == user_id,
            Tag.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_global_tags(self) -> List[Tag]:
        """Get all global tags (no owner)."""
        statement = select(Tag).where(
            Tag.owner_id.is_(None),
            Tag.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def update_tag(
        self, tag_id: UUID, **kwargs: Any
    ) -> Optional[Tag]:
        """Update a tag."""
        return self.repository.update(tag_id, **kwargs)
    
    def delete_tag(self, tag_id: UUID) -> bool:
        """Soft-delete a tag."""
        tag = self.get_tag(tag_id)
        if tag is None:
            return False
        
        def operation(db: Session) -> bool:
            tag.is_active = False
            db.add(tag)
            return True
        
        return self._execute_in_transaction(operation)


class QuestionTagService(BaseService):
    """Service for question-tag relationship operations."""
    
    def __init__(self):
        from app.repositories.question_tag_repository import QuestionTagRepository
        super().__init__(QuestionTagRepository)
    
    def add_tag_to_question(
        self, question_id: UUID, tag_id: UUID
    ) -> QuestionTag:
        """Add a tag to a question."""
        
        def operation(db: Session) -> QuestionTag:
            # Check if tag already exists on question
            existing = (
                db.execute(
                    select(QuestionTag).where(
                        QuestionTag.question_id == question_id,
                        QuestionTag.tag_id == tag_id,
                    )
                )
                .scalar_one_or_none()
            )
            if existing:
                raise ConflictError(
                    detail="Tag already assigned to this question"
                )
            
            question_tag = QuestionTag(
                question_id=question_id,
                tag_id=tag_id,
            )
            db.add(question_tag)
            return question_tag
        
        return self._execute_in_transaction(operation)
    
    def remove_tag_from_question(
        self, question_id: UUID, tag_id: UUID
    ) -> bool:
        """Remove a tag from a question."""
        
        def operation(db: Session) -> bool:
            question_tag = (
                db.execute(
                    select(QuestionTag).where(
                        QuestionTag.question_id == question_id,
                        QuestionTag.tag_id == tag_id,
                    )
                )
                .scalar_one_or_none()
            )
            
            if question_tag is None:
                return False
            
            db.delete(question_tag)
            return True
        
        return self._execute_in_transaction(operation)
    
    def get_tags_by_question(self, question_id: UUID) -> List[Tag]:
        """Get all tags for a question."""
        statement = select(Tag).join(QuestionTag).where(
            QuestionTag.question_id == question_id,
            Tag.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_questions_by_tag(self, tag_id: UUID) -> List[Question]:
        """Get all questions with a specific tag."""
        statement = select(Question).join(QuestionTag).where(
            QuestionTag.tag_id == tag_id,
            Question.is_active == True,
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()


class QuestionCodeExampleService(BaseService):
    """Service for question code example operations."""
    
    def __init__(self):
        from app.repositories.question_code_example_repository import (
            QuestionCodeExampleRepository,
        )
        super().__init__(QuestionCodeExampleRepository)
    
    def create_code_example(
        self,
        question_id: UUID,
        language: str,
        title: str,
        source_code: str,
        expected_output: Optional[str] = None,
        explanation: Optional[str] = None,
    ) -> QuestionCodeExample:
        """Create a new code example."""
        
        def operation(db: Session) -> QuestionCodeExample:
            code_example = QuestionCodeExample(
                question_id=question_id,
                language=language,
                title=title,
                source_code=source_code,
                expected_output=expected_output,
                explanation=explanation,
            )
            db.add(code_example)
            return code_example
        
        return self._execute_in_transaction(operation)
    
    def get_code_examples_by_question(
        self, question_id: UUID
    ) -> List[QuestionCodeExample]:
        """Get all code examples for a question."""
        statement = select(QuestionCodeExample).where(
            QuestionCodeExample.question_id == question_id,
            QuestionCodeExample.is_active == True,
        ).order_by(QuestionCodeExample.display_order)
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def update_code_example(
        self, example_id: UUID, **kwargs: Any
    ) -> Optional[QuestionCodeExample]:
        """Update a code example."""
        return self.repository.update(example_id, **kwargs)


class QuestionFollowupService(BaseService):
    """Service for question follow-up operations."""
    
    def __init__(self):
        from app.repositories.question_followup_repository import (
            QuestionFollowupRepository,
        )
        super().__init__(QuestionFollowupRepository)
    
    def create_followup(
        self,
        question_id: UUID,
        followup_question: str,
        followup_answer: Optional[str] = None,
    ) -> QuestionFollowup:
        """Create a new follow-up question."""
        
        def operation(db: Session) -> QuestionFollowup:
            followup = QuestionFollowup(
                question_id=question_id,
                followup_question=followup_question,
                followup_answer=followup_answer,
            )
            db.add(followup)
            return followup
        
        return self._execute_in_transaction(operation)
    
    def get_followups_by_question(self, question_id: UUID) -> List[QuestionFollowup]:
        """Get all follow-ups for a question."""
        statement = select(QuestionFollowup).where(
            QuestionFollowup.question_id == question_id,
        ).order_by(QuestionFollowup.display_order)
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def update_followup(
        self, followup_id: UUID, **kwargs: Any
    ) -> Optional[QuestionFollowup]:
        """Update a follow-up."""
        return self.repository.update(followup_id, **kwargs)


class QuestionReferenceService(BaseService):
    """Service for question reference operations."""
    
    def __init__(self):
        from app.repositories.question_reference_repository import (
            QuestionReferenceRepository,
        )
        super().__init__(QuestionReferenceRepository)
    
    def create_reference(
        self,
        question_id: UUID,
        title: str,
        source_url: str,
    ) -> QuestionReference:
        """Create a new question reference."""
        
        def operation(db: Session) -> QuestionReference:
            reference = QuestionReference(
                question_id=question_id,
                title=title,
                source_url=source_url,
            )
            db.add(reference)
            return reference
        
        return self._execute_in_transaction(operation)
    
    def get_references_by_question(self, question_id: UUID) -> List[QuestionReference]:
        """Get all references for a question."""
        statement = select(QuestionReference).where(
            QuestionReference.question_id == question_id,
        ).order_by(QuestionReference.id)
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def update_reference(
        self, reference_id: UUID, **kwargs: Any
    ) -> Optional[QuestionReference]:
        """Update a reference."""
        return self.repository.update(reference_id, **kwargs)


class QuestionProgressService(BaseService):
    """Service for question progress tracking."""
    
    def __init__(self):
        from app.repositories.question_progress_repository import (
            QuestionProgressRepository,
        )
        super().__init__(QuestionProgressRepository)
    
    def update_progress(
        self,
        user_id: UUID,
        question_id: UUID,
        status: QuestionProgressStatus,
        confidence_level: int = 1,
    ) -> QuestionProgress:
        """Update question progress."""
        
        def operation(db: Session) -> QuestionProgress:
            # Check if progress record exists
            progress = (
                db.execute(
                    select(QuestionProgress).where(
                        QuestionProgress.user_id == user_id,
                        QuestionProgress.question_id == question_id,
                    )
                )
                .scalar_one_or_none()
            )
            
            from datetime import datetime, timedelta, timezone
            days_to_next = {
                1: 1,
                2: 3,
                3: 7,
                4: 14,
                5: 30,
            }
            days = days_to_next.get(confidence_level, 7)
            now = datetime.now(timezone.utc)
            if progress:
                progress.status = status
                progress.confidence_level = confidence_level
                progress.revision_count += 1
                progress.last_reviewed_at = now
                if status == QuestionProgressStatus.COMPLETED:
                    progress.completed_at = now
                progress.next_review_at = now + timedelta(days=days)
                db.add(progress)
            else:
                progress = QuestionProgress(
                    user_id=user_id,
                    question_id=question_id,
                    status=status,
                    confidence_level=confidence_level,
                    revision_count=1,
                    last_reviewed_at=now,
                    next_review_at=now + timedelta(days=days),
                )
                if status == QuestionProgressStatus.COMPLETED:
                    progress.completed_at = now
                db.add(progress)
            
            return progress
        
        return self._execute_in_transaction(operation)
    
    def get_progress_by_user_question(
        self, user_id: UUID, question_id: UUID
    ) -> Optional[QuestionProgress]:
        """Get progress for a specific user and question."""
        statement = select(QuestionProgress).where(
            QuestionProgress.user_id == user_id,
            QuestionProgress.question_id == question_id,
        )
        
        result = self.db.execute(statement)
        return result.scalar_one_or_none()
    
    def get_progress_by_user(self, user_id: UUID) -> List[QuestionProgress]:
        """Get all progress for a user."""
        statement = select(QuestionProgress).where(
            QuestionProgress.user_id == user_id,
        ).order_by(QuestionProgress.last_reviewed_at.desc())
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def get_pending_revisions(self, user_id: UUID) -> List[QuestionProgress]:
        """Get questions pending revision for a user."""
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        
        statement = select(QuestionProgress).where(
            QuestionProgress.user_id == user_id,
            QuestionProgress.next_review_at <= now,
            QuestionProgress.status.in_(
                [
                    QuestionProgressStatus.NOT_STARTED,
                    QuestionProgressStatus.NEEDS_REVISION,
                ]
            ),
        )
        
        result = self.db.execute(statement)
        return result.scalars().all()


class BookmarkService(BaseService):
    """Service for bookmark operations."""
    
    def __init__(self):
        from app.repositories.bookmark_repository import BookmarkRepository
        super().__init__(BookmarkRepository)
    
    def toggle_bookmark(self, user_id: UUID, question_id: UUID) -> Optional[Bookmark]:
        """Toggle a bookmark for a question."""
        
        def operation(db: Session) -> Optional[Bookmark]:
            # Check if bookmark already exists
            bookmark = (
                db.execute(
                    select(Bookmark).where(
                        Bookmark.user_id == user_id,
                        Bookmark.question_id == question_id,
                    )
                )
                .scalar_one_or_none()
            )
            
            if bookmark:
                # Remove bookmark
                db.delete(bookmark)
                return None
            else:
                # Add bookmark
                bookmark = Bookmark(
                    user_id=user_id,
                    question_id=question_id,
                )
                db.add(bookmark)
                return bookmark
        
        return self._execute_in_transaction(operation)
    
    def is_bookmarked(self, user_id: UUID, question_id: UUID) -> bool:
        """Check if a question is bookmarked by a user."""
        bookmark = (
            self.db.execute(
                select(Bookmark).where(
                    Bookmark.user_id == user_id,
                    Bookmark.question_id == question_id,
                )
            )
            .scalar_one_or_none()
        )
        
        return bookmark is not None
    
    def get_bookmarks_by_user(self, user_id: UUID) -> List[Bookmark]:
        """Get all bookmarks for a user."""
        statement = select(Bookmark).where(
            Bookmark.user_id == user_id,
        ).order_by(Bookmark.created_at.desc())
        
        result = self.db.execute(statement)
        return result.scalars().all()


class UserNoteService(BaseService):
    """Service for user note operations."""
    
    def __init__(self):
        from app.repositories.user_note_repository import UserNoteRepository
        super().__init__(UserNoteRepository)
    
    def create_note(
        self,
        user_id: UUID,
        question_id: UUID,
        note: str,
    ) -> UserNote:
        """Create a new user note."""
        
        def operation(db: Session) -> UserNote:
            # Check if note already exists for this user-question pair
            existing = (
                db.execute(
                    select(UserNote).where(
                        UserNote.user_id == user_id,
                        UserNote.question_id == question_id,
                    )
                )
                .scalar_one_or_none()
            )
            
            if existing:
                # Update existing note
                existing.note = note
                existing.updated_at = func.now()
                db.add(existing)
                return existing
            else:
                # Create new note
                note_obj = UserNote(
                    user_id=user_id,
                    question_id=question_id,
                    note=note,
                )
                db.add(note_obj)
                return note_obj
        
        return self._execute_in_transaction(operation)
    
    def get_note_by_user_question(
        self, user_id: UUID, question_id: UUID
    ) -> Optional[UserNote]:
        """Get a note for a specific user and question."""
        statement = select(UserNote).where(
            UserNote.user_id == user_id,
            UserNote.question_id == question_id,
        )
        
        result = self.db.execute(statement)
        return result.scalar_one_or_none()
    
    def get_notes_by_user(self, user_id: UUID) -> List[UserNote]:
        """Get all notes for a user."""
        statement = select(UserNote).where(
            UserNote.user_id == user_id,
        ).order_by(UserNote.updated_at.desc())
        
        result = self.db.execute(statement)
        return result.scalars().all()


class PracticeSessionService(BaseService):
    """Service for practice session operations."""
    
    def __init__(self):
        from app.repositories.practice_session_repository import (
            PracticeSessionRepository,
        )
        super().__init__(PracticeSessionRepository)
    
    def create_session(
        self,
        user_id: UUID,
        technology_id: Optional[UUID],
        session_type: PracticeSessionType,
        total_questions: int = 10,
    ) -> PracticeSession:
        """Create a new practice session."""
        
        def operation(db: Session) -> PracticeSession:
            session = PracticeSession(
                user_id=user_id,
                technology_id=technology_id,
                session_type=session_type,
                total_questions=total_questions,
            )
            db.add(session)
            return session
        
        return self._execute_in_transaction(operation)
    
    def get_session(self, session_id: UUID) -> Optional[PracticeSession]:
        """Get a practice session by ID."""
        return self.repository.get_by_id(session_id)
    
    def get_sessions_by_user(self, user_id: UUID) -> List[PracticeSession]:
        """Get all practice sessions for a user."""
        statement = select(PracticeSession).where(
            PracticeSession.user_id == user_id,
        ).order_by(PracticeSession.started_at.desc())
        
        result = self.db.execute(statement)
        return result.scalars().all()
    
    def complete_session(
        self, session_id: UUID, score: float, status: PracticeSessionStatus
    ) -> Optional[PracticeSession]:
        """Complete a practice session."""
        
        def operation(db: Session) -> Optional[PracticeSession]:
            session = self.get_session(session_id)
            if session is None:
                return None
            
            session.score = score
            session.status = status
            session.completed_at = func.now()
            db.add(session)
            return session
        
        return self._execute_in_transaction(operation)


class PracticeAnswerService(BaseService):
    """Service for practice answer operations."""
    
    def __init__(self):
        from app.repositories.practice_answer_repository import (
            PracticeAnswerRepository,
        )
        super().__init__(PracticeAnswerRepository)
    
    def create_answer(
        self,
        session_id: UUID,
        question_id: UUID,
        submitted_answer: str,
        self_rating: int,
    ) -> PracticeAnswer:
        """Create a new practice answer."""
        
        def operation(db: Session) -> PracticeAnswer:
            # Check if answer already exists for this session-question pair
            existing = (
                db.execute(
                    select(PracticeAnswer).where(
                        PracticeAnswer.session_id == session_id,
                        PracticeAnswer.question_id == question_id,
                    )
                )
                .scalar_one_or_none()
            )
            
            if existing:
                # Update existing answer
                existing.submitted_answer = submitted_answer
                existing.self_rating = self_rating
                existing.answered_at = func.now()
                db.add(existing)
                return existing
            else:
                # Calculate correctness (simple comparison - would be more sophisticated in reality)
                # For now, we'll mark it as not automatically correct
                is_correct = False  # Would need answer key comparison
                
                answer = PracticeAnswer(
                    session_id=session_id,
                    question_id=question_id,
                    submitted_answer=submitted_answer,
                    self_rating=self_rating,
                    is_correct=is_correct,
                    answered_at=func.now(),
                )
                db.add(answer)
                return answer
        
        return self._execute_in_transaction(operation)
    
    def get_answers_by_session(self, session_id: UUID) -> List[PracticeAnswer]:
        """Get all answers for a practice session."""
        statement = select(PracticeAnswer).where(
            PracticeAnswer.session_id == session_id,
        ).order_by(PracticeAnswer.answered_at)
        
        result = self.db.execute(statement)
        return result.scalars().all()


class AuditLogService(BaseService):
    """Service for audit log operations."""
    
    def __init__(self):
        from app.repositories.audit_log_repository import AuditLogRepository
        super().__init__(AuditLogRepository)
    
    def log_action(
        self,
        user_id: UUID,
        action: str,
        entity_type: str,
        entity_id: Optional[UUID] = None,
        safe_metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Log an action to the audit trail."""
        
        def operation(db: Session) -> AuditLog:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                safe_metadata=json.dumps(safe_metadata) if safe_metadata else None,
            )
            db.add(audit_log)
            return audit_log
        
        return self._execute_in_transaction(operation)