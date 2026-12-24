"""
SQLAlchemy models for TechPrep AI application.
Defines all database tables and relationships as specified in the requirements.
"""

from uuid import UUID
from sqlalchemy import (
    Uuid,
    String,
    Text,
    Boolean,
    Integer,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    func,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import (
    relationship,
    declarative_base,
    Mapped,
    mapped_column,
)
from sqlalchemy.sql import expression
from enum import Enum
from datetime import datetime, timezone
from typing import Any, Optional, List

from app.core.db.session import Base
from app.core.db.base import BaseModel


# ============================================================
# Enum Types
# ============================================================


class UserRole(str, Enum):
    """User roles for the application."""
    ADMIN = "admin"
    LEARNER = "learner"


class TechnologyVisibility(str, Enum):
    """Technology visibility settings."""
    GLOBAL = "global"
    PRIVATE = "private"


class CategoryVisibility(str, Enum):
    """Category visibility settings."""
    GLOBAL = "global"
    PRIVATE = "private"


class QuestionStatus(str, Enum):
    """Question status values."""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class QuestionType(str, Enum):
    """Supported question types."""
    THEORETICAL = "theoretical"
    CODING = "coding"
    SCENARIO_BASED = "scenario-based"
    SYSTEM_DESIGN = "system-design"
    DEBUGGING = "debugging"
    MULTIPLE_CHOICE = "multiple-choice"
    PROJECT_EXPERIENCE = "project-experience"


class DifficultyLevel(str, Enum):
    """Supported difficulty levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class PracticeSessionType(str, Enum):
    """Practice session types."""
    REVISE = "revise"
    TEST = "test"
    RANDOM = "random"


class QuestionProgressStatus(str, Enum):
    """Question progress status."""
    NOT_STARTED = "not_started"
    LEARNING = "learning"
    COMPLETED = "completed"
    NEEDS_REVISION = "needs_revision"


class PracticeSessionStatus(str, Enum):
    """Practice session status."""
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


# ============================================================
# Models
# ============================================================


class User(BaseModel):
    """
    Users table.
    Stores user account information with authentication details.
    """
    
    __tablename__ = "users"
    
    # Unique constraints
    __table_args__ = (
        UniqueConstraint("username", name="uq_users_username"),
        UniqueConstraint("email", name="uq_users_email"),
    )
    
    # Columns
    username: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False,
        index=True,
    )
    email: Mapped[str] = mapped_column(
        String(254),
        unique=True,
        nullable=False,
        index=True,
    )
    password_hash: Mapped[str] = mapped_column(
        String(256),
        nullable=False,
    )
    full_name: Mapped[Optional[str]] = mapped_column(
        String(200),
        nullable=True,
    )
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        default=UserRole.LEARNER,
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    
    # Relationships
    personal_technologies = relationship(
        "Technology",
        foreign_keys="Technology.owner_id",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    personal_questions = relationship(
        "Question",
        foreign_keys="Question.created_by",
        back_populates="creator",
        cascade="all, delete-orphan",
    )
    bookmarks = relationship(
        "Bookmark",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    notes = relationship(
        "UserNote",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    question_progress = relationship(
        "QuestionProgress",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    practice_sessions = relationship(
        "PracticeSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    audit_logs = relationship(
        "AuditLog",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    refresh_sessions = relationship(
        "RefreshSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self) -> str:
        return f"<User(username={self.username}, role={self.role})>"


class RefreshSession(BaseModel):
    """
    Refresh sessions table.
    Stores refresh tokens for JWT authentication with HttpOnly cookie storage.
    """
    
    __tablename__ = "refresh_sessions"
    
    # Unique constraint
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_refresh_sessions_user_id"),
    )
    
    # Columns
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash: Mapped[str] = mapped_column(
        String(256),
        nullable=False,
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    revoked_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Relationships
    user = relationship("User", back_populates="refresh_sessions")
    
    def is_valid(self) -> bool:
        """Check if refresh session is valid (not expired and not revoked)."""
        now = datetime.now(timezone.utc)
        return (
            self.is_active
            and self.expires_at > now
            and self.revoked_at is None
        )
    
    def __repr__(self) -> str:
        return f"<RefreshSession(user_id={self.user_id})>"


class Technology(BaseModel):
    """
    Technologies table.
    Stores technology information with visibility and ownership.
    Every newly created active technology automatically appears as a separate technology tab.
    """
    
    __tablename__ = "technologies"
    
    # Columns
    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        index=True,
    )
    slug: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False,
        index=True,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    icon: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )
    colour: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    visibility: Mapped[TechnologyVisibility] = mapped_column(
        SQLEnum(TechnologyVisibility),
        default=TechnologyVisibility.PRIVATE,
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    owner_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    archived_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Relationships
    owner = relationship(
        "User",
        foreign_keys=[owner_id],
        back_populates="personal_technologies",
    )
    categories = relationship(
        "Category",
        back_populates="technology",
        cascade="all, delete-orphan",
    )
    practice_sessions = relationship(
        "PracticeSession",
        back_populates="technology",
        cascade="all, delete-orphan",
    )
    
    # Constraints - prevent duplicate technology names within same ownership scope
    __table_args__ = (
        UniqueConstraint(
            "name", 
            "owner_id", 
            name="uq_technologies_name_owner",
            # This ensures same name can exist if owner_id is different (private technologies)
            # But we need to handle this: same name globally should be prevented when owner_id is None
        ),
    )
    
    @property
    def is_global(self) -> bool:
        """Check if technology is visible globally."""
        return self.visibility == TechnologyVisibility.GLOBAL
    
    @property
    def is_private(self) -> bool:
        """Check if technology is private to owner."""
        return self.visibility == TechnologyVisibility.PRIVATE
    
    def __repr__(self) -> str:
        return f"<Technology(name={self.name}, visibility={self.visibility})>"


class Category(BaseModel):
    """
    Categories table.
    Groups topics under technologies.
    """
    
    __tablename__ = "categories"
    
    # Columns
    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        index=True,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    technology_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("technologies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    visibility: Mapped[CategoryVisibility] = mapped_column(
        SQLEnum(CategoryVisibility),
        default=CategoryVisibility.GLOBAL,
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    
    # Relationships
    technology = relationship(
        "Technology",
        back_populates="categories",
    )
    topics = relationship(
        "Topic",
        back_populates="category",
        cascade="all, delete-orphan",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "name", 
            "technology_id", 
            name="uq_categories_name_technology",
        ),
    )
    
    def __repr__(self) -> str:
        return f"<Category(name={self.name}, tech={self.technology_id})>"


class Topic(BaseModel):
    """
    Topics table.
    Groups questions under categories.
    """
    
    __tablename__ = "topics"
    
    # Columns
    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        index=True,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    category_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    
    # Relationships
    category = relationship(
        "Category",
        back_populates="topics",
    )
    questions = relationship(
        "Question",
        back_populates="topic",
        cascade="all, delete-orphan",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "name", 
            "category_id", 
            name="uq_topics_name_category",
        ),
    )
    
    def __repr__(self) -> str:
        return f"<Topic(name={self.name}, category={self.category_id})>"


class Question(BaseModel):
    """
    Questions table.
    Core interview questions with answers, examples, and metadata.
    """
    
    __tablename__ = "questions"
    
    # Columns
    question: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        index=True,
    )
    short_answer: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    detailed_answer: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    practical_example: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    real_world_use_case: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    common_mistakes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    difficulty: Mapped[DifficultyLevel] = mapped_column(
        SQLEnum(DifficultyLevel),
        default=DifficultyLevel.BEGINNER,
        nullable=False,
        index=True,
    )
    question_type: Mapped[QuestionType] = mapped_column(
        SQLEnum(QuestionType),
        default=QuestionType.THEORETICAL,
        nullable=False,
        index=True,
    )
    experience_level: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )
    estimated_reading_minutes: Mapped[int] = mapped_column(
        Integer,
        default=5,
        nullable=False,
    )
    status: Mapped[QuestionStatus] = mapped_column(
        SQLEnum(QuestionStatus),
        default=QuestionStatus.DRAFT,
        nullable=False,
        index=True,
    )
    is_frequently_asked: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    visibility: Mapped[str] = mapped_column(
        String(20),
        default="global",
        nullable=False,
        index=True,
    )
    topic_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_by: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    archived_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    
    # Relationships
    topic = relationship(
        "Topic",
        back_populates="questions",
    )
    bookmarks_ref = relationship(
        "Bookmark",
        back_populates="question",
        cascade="all, delete-orphan",
        foreign_keys="Bookmark.question_id",
    )
    code_examples = relationship(
        "QuestionCodeExample",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    followups = relationship(
        "QuestionFollowup",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    references = relationship(
        "QuestionReference",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    tags = relationship(
        "Tag",
        secondary="question_tags",
        back_populates="questions",
    )
    question_options = relationship(
        "QuestionOption",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    progress = relationship(
        "QuestionProgress",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    notes = relationship(
        "UserNote",
        back_populates="question",
        cascade="all, delete-orphan",
    )
    creator = relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="personal_questions",
    )
    
    # Constraints
    __table_args__ = (
        # Prevent duplicate questions within same topic using normalized question text
        UniqueConstraint(
            "question", 
            "topic_id", 
            name="uq_questions_text_topic",
            # Note: Full normalization would require LOWER() but SQL unique constraint
            # works with exact text. We'll handle normalization at application level.
        ),
    )
    
    @property
    def is_draft(self) -> bool:
        """Check if question is in draft status."""
        return self.status == QuestionStatus.DRAFT
    
    @property
    def is_published(self) -> bool:
        """Check if question is published."""
        return self.status == QuestionStatus.PUBLISHED
    
    @property
    def is_archived(self) -> bool:
        """Check if question is archived."""
        return self.status == QuestionStatus.ARCHIVED
    
    @property
    def is_global(self) -> bool:
        """Check if question is globally visible."""
        return self.visibility == "global"
    
    @property
    def is_private(self) -> bool:
        """Check if question is private to creator."""
        return self.visibility == "private"
    
    @property
    def category_id(self) -> Optional[UUID]:
        """Get the category ID through the topic relationship."""
        if self.topic:
            return self.topic.category_id
        return None
    
    @property
    def technology_id(self) -> Optional[UUID]:
        """Get the technology ID through the topic -> category -> technology chain."""
        if self.topic and self.topic.category:
            return self.topic.category.technology_id
        return None
    
    @property
    def category_name(self) -> Optional[str]:
        """Get the category name through the topic relationship."""
        if self.topic and self.topic.category:
            return self.topic.category.name
        return None
    
    @property
    def technology_name(self) -> Optional[str]:
        """Get the technology name through the topic -> category -> technology chain."""
        if self.topic and self.topic.category and self.topic.category.technology:
            return self.topic.category.technology.name
        return None
    
    def __repr__(self) -> str:
        return f"<Question(id={self.id[:8]}... difficulty={self.difficulty} visibility={self.visibility})>"


class QuestionCodeExample(BaseModel):
    """
    Code examples for questions.
    Stores programming solutions and explanations.
    """
    
    __tablename__ = "question_code_examples"
    
    # Columns
    language: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    source_code: Mapped[Text] = mapped_column(
        Text,
        nullable=False,
    )
    expected_output: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    explanation: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    
    # Relationships
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    question = relationship(
        "Question",
        back_populates="code_examples",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "question_id", 
            "language", 
            name="uq_code_examples_question_lang",
        ),
        Index("ix_code_examples_question_id", "question_id"),
    )
    
    def __repr__(self) -> str:
        return f"<CodeExample(language={self.language}, title={self.title[:30]}...)>"


class QuestionFollowup(BaseModel):
    """
    Follow-up questions and answers.
    Stores additional questions related to a main question.
    """
    
    __tablename__ = "question_followups"
    
    # Columns
    followup_question: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    followup_answer: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    
    # Relationships
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    question = relationship(
        "Question",
        back_populates="followups",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "question_id", 
            display_order, 
            name="uq_followups_question_order",
        ),
        Index("ix_followups_question_id", "question_id"),
    )
    
    def __repr__(self) -> str:
        return f"<Followup(question={self.question_id[:8]}...)>"


class Tag(BaseModel):
    """
    Tags table.
    Tags for categorizing and filtering questions.
    Personal tags are owner-specific; global tags are shared.
    """
    
    __tablename__ = "tags"
    
    # Columns
    name: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
        index=True,
    )
    slug: Mapped[str] = mapped_column(
        String(80),
        unique=True,
        nullable=False,
        index=True,
    )
    owner_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=expression.true(),
        nullable=False,
    )
    
    # Relationships
    owner = relationship(
        "User",
        foreign_keys=[owner_id],
    )
    questions = relationship(
        "Question",
        secondary="question_tags",
        back_populates="tags",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "name", 
            "owner_id", 
            name="uq_tags_name_owner",
        ),
    )
    
    def __repr__(self) -> str:
        return f"<Tag(name={self.name}, slug={self.slug})>"


class QuestionTag(BaseModel):
    """
    Junction table for question-tag many-to-many relationship.
    """
    
    __tablename__ = "question_tags"
    
    # Columns
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    
    # Relationships (overlap with the many-to-many Question.tags / Tag.questions)
    question = relationship("Question", overlaps="questions,tags")
    tag = relationship("Tag", overlaps="questions,tags")
    
    __table_args__ = (
        UniqueConstraint(
            "question_id", 
            "tag_id", 
            name="uq_question_tags_question_tag",
        ),
    )
    
    def __repr__(self) -> str:
        return f"<QuestionTag(question={self.question_id[:8]}, tag={self.tag_id[:8]})>"


class QuestionReference(BaseModel):
    """
    Question references and sources.
    Stores external references, URLs, and verification status.
    """
    
    __tablename__ = "question_references"
    
    # Columns
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    source_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Relationships
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    question = relationship(
        "Question",
        back_populates="references",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "question_id", 
            "source_url", 
            name="uq_references_question_url",
        ),
        Index("ix_references_question_id", "question_id"),
    )
    
    def __repr__(self) -> str:
        return f"<Reference(title={self.title[:30]}...)>"


class QuestionProgress(BaseModel):
    """
    Question progress tracking.
    Tracks user progress through interview questions.
    """
    
    __tablename__ = "question_progress"
    
    # Columns
    status: Mapped[QuestionProgressStatus] = mapped_column(
        SQLEnum(QuestionProgressStatus),
        default=QuestionProgressStatus.NOT_STARTED,
        nullable=False,
        index=True,
    )
    confidence_level: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )
    revision_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    last_reviewed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    next_review_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Relationships
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Constraints - composite unique constraint for bookmarks and progress
    __table_args__ = (
        UniqueConstraint(
            "user_id", 
            "question_id", 
            name="uq_progress_user_question",
        ),
        Index("ix_progress_user_id", "user_id"),
        Index("ix_progress_question_id", "question_id"),
        Index("ix_progress_next_review", "next_review_at"),
    )
    
    # Relationships
    user = relationship("User", back_populates="question_progress")
    question = relationship("Question", back_populates="progress")
    
    def __repr__(self) -> str:
        return f"<Progress(user={self.user_id[:8]}... question={self.question_id[:8]}... status={self.status})>"


class Bookmark(BaseModel):
    """
    Bookmarks table.
    Users can bookmark questions for later review.
    Composite unique constraint on (user_id, question_id).
    """
    
    __tablename__ = "bookmarks"
    
    # Columns
    
    # Relationships
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Constraints
    __table_args__ = (
        UniqueConstraint(
            "user_id", 
            "question_id", 
            name="uq_bookmarks_user_question",
        ),
    )
    
    # Relationships
    user = relationship("User", back_populates="bookmarks")
    question = relationship("Question", back_populates="bookmarks_ref")
    
    def __repr__(self) -> str:
        return f"<Bookmark(user={self.user_id[:8]}... question={self.question_id[:8]})>"


class UserNote(BaseModel):
    """
    User notes table.
    Users can add private notes to questions.
    """
    
    __tablename__ = "user_notes"
    
    # Columns
    note: Mapped[Text] = mapped_column(
        Text,
        nullable=False,
    )
    
    # Relationships
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Constraints
    __table_args__ = (
        UniqueConstraint(
            "user_id", 
            "question_id", 
            name="uq_notes_user_question",
        ),
        Index("ix_notes_user_id", "user_id"),
        Index("ix_notes_question_id", "question_id"),
    )
    
    # Relationships
    user = relationship("User", back_populates="notes")
    question = relationship("Question", back_populates="notes")
    
    def __repr__(self) -> str:
        return f"<Note(user={self.user_id[:8]}... question={self.question_id[:8]})>"


class QuestionOption(BaseModel):
    """
    Multiple choice question options.
    Stores MCQ options with correctness marking.
    """
    
    __tablename__ = "question_options"
    
    # Columns
    option_text: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    is_correct: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    explanation: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    
    # Relationships
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    question = relationship(
        "Question",
        back_populates="question_options",
    )
    
    __table_args__ = (
        UniqueConstraint(
            "question_id", 
            "display_order", 
            name="uq_options_question_order",
        ),
        Index("ix_options_question_id", "question_id"),
    )
    
    def __repr__(self) -> str:
        return f"<Option(question={self.question_id[:8]}... correct={self.is_correct})>"


class PracticeSession(BaseModel):
    """
    Practice sessions table.
    Tracks practice test sessions for users.
    """
    
    __tablename__ = "practice_sessions"
    
    # Columns
    session_type: Mapped[PracticeSessionType] = mapped_column(
        SQLEnum(PracticeSessionType),
        default=PracticeSessionType.REVISE,
        nullable=False,
    )
    total_questions: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    score: Mapped[Optional[float]] = mapped_column(
        Integer,
        nullable=True,
    )
    status: Mapped[PracticeSessionStatus] = mapped_column(
        SQLEnum(PracticeSessionStatus),
        default=PracticeSessionStatus.IN_PROGRESS,
        nullable=False,
    )
    
    # Relationships
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    technology_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("technologies.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    
    # Relationships
    user = relationship("User", back_populates="practice_sessions")
    technology = relationship("Technology", back_populates="practice_sessions")
    answers = relationship(
        "PracticeAnswer",
        back_populates="session",
        cascade="all, delete-orphan",
    )
    
    __table_args__ = (
        Index("ix_practice_sessions_status", "status"),
    )
    
    def __repr__(self) -> str:
        return f"<PracticeSession(user={self.user_id[:8]}... tech={self.technology_id[:8]}... status={self.status})>"


class PracticeAnswer(BaseModel):
    """
    Practice answers table.
    Stores answers submitted during practice sessions with self-ratings.
    """
    
    __tablename__ = "practice_answers"
    
    # Columns
    submitted_answer: Mapped[Text] = mapped_column(
        Text,
        nullable=False,
    )
    self_rating: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )
    is_correct: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    feedback: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    answered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    
    # Relationships
    session_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("practice_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    question_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="SET NULL"),
        nullable=True,
    )
    
    # Relationships
    session = relationship(
        "PracticeSession",
        back_populates="answers",
    )
    question = relationship(
        "Question",
    )
    
    __table_args__ = (
        Index("ix_practice_answers_session_id", "session_id"),
        Index("ix_practice_answers_question_id", "question_id"),
        Index("ix_practice_answers_correct", "is_correct"),
    )
    
    def __repr__(self) -> str:
        return f"<Answer(session={self.session_id[:8]}... correct={self.is_correct})>"


class AuditLog(BaseModel):
    """
    Audit logs table.
    Tracks all significant actions for security and compliance.
    """
    
    __tablename__ = "audit_logs"
    
    # Columns
    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    entity_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )
    entity_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        nullable=True,
        index=True,
    )
    safe_metadata: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    
    # Relationships
    user_id: Mapped[Optional[UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    __table_args__ = (
        Index("ix_audit_logs_created_at", "created_at"),
        Index("ix_audit_logs_entity", "entity_type", "entity_id"),
    )
    
    def __repr__(self) -> str:
        return f"<AuditLog(action={self.action} entity={self.entity_type})>"