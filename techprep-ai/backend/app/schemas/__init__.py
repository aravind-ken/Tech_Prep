"""Pydantic schemas for TechPrep AI application.
Request/response models for API validation and serialization.
"""

from typing import Optional, List, Any, Dict
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, field_validator, model_validator
from enum import Enum


# ============================================================
# Enum Schemas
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
# Base Schemas
# ============================================================


class BaseSchema(BaseModel):
    """Base schema with common functionality."""
    
    model_config = {"from_attributes": True}
    
    @property
    def model_pk(self) -> int | str:
        """Get the primary key for change tracking."""
        return getattr(self, 'id', None)


# ============================================================
# Auth Schemas
# ============================================================


class TokenData(BaseSchema):
    """Token data schema."""
    sub: Optional[str] = None
    exp: Optional[int] = None
    type: Optional[str] = None


class TokenResponse(BaseSchema):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RegisterRequest(BaseSchema):
    """User registration request schema."""
    username: str = Field(..., min_length=3, max_length=120)
    email: str = Field(..., max_length=254)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = Field(None, max_length=200)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if '@' not in v:
            raise ValueError('Invalid email format')
        return v.lower()
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v


class LoginRequest(BaseSchema):
    """User login request schema."""
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class ChangePasswordRequest(BaseSchema):
    """Change password request schema."""
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8)
    
    @field_validator('new_password')
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v


# ============================================================
# User Schemas
# ============================================================


class UserResponse(BaseSchema):
    """User response schema."""
    id: UUID
    username: str
    email: str
    full_name: Optional[str] = None
    role: UserRole
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ============================================================
# Technology Schemas
# ============================================================


class TechnologyCreate(BaseSchema):
    """Create technology schema."""
    name: str = Field(..., max_length=120)
    slug: str = Field(..., max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    icon: Optional[str] = Field(None, max_length=100)
    colour: Optional[str] = Field(None, max_length=20)
    display_order: int = Field(0, ge=0)
    visibility: TechnologyVisibility = TechnologyVisibility.GLOBAL
    is_active: bool = True
    
    @field_validator('slug')
    @classmethod
    def validate_slug(cls, v: str) -> str:
        # Convert to slug format
        return v.lower().replace(' ', '-').replace('_', '-')


class TechnologyUpdate(BaseSchema):
    """Update technology schema."""
    name: Optional[str] = Field(None, max_length=120)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    icon: Optional[str] = Field(None, max_length=100)
    colour: Optional[str] = Field(None, max_length=20)
    display_order: Optional[int] = Field(None, ge=0)
    visibility: Optional[TechnologyVisibility] = None
    is_active: Optional[bool] = None


class TechnologyResponse(BaseSchema):
    """Technology response schema."""
    id: UUID
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = None
    colour: Optional[str] = None
    display_order: int
    visibility: TechnologyVisibility
    is_active: bool
    owner_id: Optional[UUID] = None
    archived_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @property
    def is_global(self) -> bool:
        return self.visibility == TechnologyVisibility.GLOBAL
    
    @property
    def is_private(self) -> bool:
        return self.visibility == TechnologyVisibility.PRIVATE


class TechnologyListResponse(BaseSchema):
    """Technology list response schema."""
    technologies: List[TechnologyResponse]
    total: int


# ============================================================
# Category Schemas
# ============================================================


class CategoryCreate(BaseSchema):
    """Create category schema."""
    technology_id: UUID
    name: str = Field(..., max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    display_order: int = Field(0, ge=0)
    visibility: CategoryVisibility = CategoryVisibility.GLOBAL
    is_active: bool = True


class CategoryUpdate(BaseSchema):
    """Update category schema."""
    name: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = Field(None, ge=0)
    visibility: Optional[CategoryVisibility] = None
    is_active: Optional[bool] = None


class CategoryResponse(BaseSchema):
    """Category response schema."""
    id: UUID
    name: str
    description: Optional[str] = None
    display_order: int
    technology_id: UUID
    visibility: CategoryVisibility
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class CategoryListResponse(BaseSchema):
    """Category list response schema."""
    categories: List[CategoryResponse]
    total: int


# ============================================================
# Topic Schemas
# ============================================================


class TopicCreate(BaseSchema):
    """Create topic schema."""
    category_id: UUID
    name: str = Field(..., max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    display_order: int = Field(0, ge=0)
    is_active: bool = True


class TopicUpdate(BaseSchema):
    """Update topic schema."""
    name: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class TopicResponse(BaseSchema):
    """Topic response schema."""
    id: UUID
    name: str
    description: Optional[str] = None
    display_order: int
    category_id: UUID
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class TopicListResponse(BaseSchema):
    """Topic list response schema."""
    topics: List[TopicResponse]
    total: int


# ============================================================
# Question Schemas
# ============================================================


class QuestionCodeExampleResponse(BaseSchema):
    """Question code example response schema."""
    id: UUID
    question_id: UUID
    language: str
    title: str
    source_code: str
    expected_output: Optional[str] = None
    explanation: Optional[str] = None
    display_order: int


class QuestionFollowupResponse(BaseSchema):
    """Question followup response schema."""
    id: UUID
    question_id: UUID
    followup_question: str
    followup_answer: Optional[str] = None
    display_order: int


class QuestionReferenceResponse(BaseSchema):
    """Question reference response schema."""
    id: UUID
    question_id: UUID
    title: str
    source_url: str
    verified_at: Optional[datetime] = None


class QuestionOptionResponse(BaseSchema):
    """Question option response schema."""
    id: UUID
    question_id: UUID
    option_text: str
    is_correct: bool
    explanation: Optional[str] = None
    display_order: int


class QuestionResponse(BaseSchema):
    """Question response schema."""
    id: UUID
    topic_id: UUID
    question: str
    short_answer: Optional[str] = None
    detailed_answer: Optional[str] = None
    practical_example: Optional[str] = None
    real_world_use_case: Optional[str] = None
    common_mistakes: Optional[str] = None
    difficulty: DifficultyLevel
    question_type: QuestionType
    experience_level: Optional[str] = None
    estimated_reading_minutes: int
    status: QuestionStatus
    is_frequently_asked: bool
    visibility: str
    created_by: Optional[UUID] = None
    topic_name: Optional[str] = None
    category_name: Optional[str] = None
    technology_name: Optional[str] = None
    code_examples: List[QuestionCodeExampleResponse] = []
    followups: List[QuestionFollowupResponse] = []
    references: List[QuestionReferenceResponse] = []
    options: List[QuestionOptionResponse] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class QuestionCreate(BaseSchema):
    """Create question schema."""
    topic_id: UUID
    question: str
    short_answer: Optional[str] = None
    detailed_answer: Optional[str] = None
    practical_example: Optional[str] = None
    real_world_use_case: Optional[str] = None
    common_mistakes: Optional[str] = None
    difficulty: DifficultyLevel = DifficultyLevel.BEGINNER
    question_type: QuestionType = QuestionType.THEORETICAL
    experience_level: Optional[str] = None
    estimated_reading_minutes: int = 5
    status: QuestionStatus = QuestionStatus.DRAFT
    is_frequently_asked: bool = False
    visibility: str = "global"


class QuestionUpdate(BaseSchema):
    """Update question schema."""
    topic_id: Optional[UUID] = None
    question: Optional[str] = None
    short_answer: Optional[str] = None
    detailed_answer: Optional[str] = None
    practical_example: Optional[str] = None
    real_world_use_case: Optional[str] = None
    common_mistakes: Optional[str] = None
    difficulty: Optional[DifficultyLevel] = None
    question_type: Optional[QuestionType] = None
    experience_level: Optional[str] = None
    estimated_reading_minutes: Optional[int] = None
    status: Optional[QuestionStatus] = None
    is_frequently_asked: Optional[bool] = None
    visibility: Optional[str] = None


class QuestionListResponse(BaseSchema):
    """Question list response schema."""
    questions: List[QuestionResponse]
    total: int
    topic_id: str


# ============================================================
# Search Schemas
# ============================================================


class QuestionSearch(BaseSchema):
    """Question search schema."""
    query: str
    technology_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    difficulty: Optional[DifficultyLevel] = None
    question_type: Optional[QuestionType] = None
    status: Optional[QuestionStatus] = None
    skip: int = 0
    limit: int = 20


# ============================================================
# Tag Schemas
# ============================================================


class TagCreate(BaseSchema):
    """Create tag schema."""
    name: str = Field(..., max_length=80)
    slug: str = Field(..., max_length=80)
    owner_id: Optional[UUID] = None
    
    @field_validator('slug')
    @classmethod
    def validate_slug(cls, v: str) -> str:
        return v.lower().replace(' ', '-').replace('_', '-')


class TagResponse(BaseSchema):
    """Tag response schema."""
    id: UUID
    name: str
    slug: str
    owner_id: Optional[UUID] = None
    is_active: bool


class TagListResponse(BaseSchema):
    """Tag list response schema."""
    tags: List[TagResponse]
    total: int


# ============================================================
# Bookmark Schemas
# ============================================================


class BookmarkCreate(BaseSchema):
    """Create bookmark schema."""
    question_id: UUID


class BookmarkResponse(BaseSchema):
    """Bookmark response schema."""
    id: UUID
    question_id: UUID
    user_id: UUID
    created_at: datetime


# ============================================================
# User Note Schemas
# ============================================================


class UserNoteCreate(BaseSchema):
    """Create user note schema."""
    question_id: UUID
    note: str = Field(..., max_length=10000)


class UserNoteUpdate(BaseSchema):
    """Update user note schema."""
    note: str = Field(..., max_length=10000)


class UserNoteResponse(BaseSchema):
    """User note response schema."""
    id: UUID
    question_id: UUID
    user_id: UUID
    note: str
    created_at: datetime
    updated_at: datetime


# ============================================================
# Practice Session Schemas
# ============================================================


class PracticeSessionCreate(BaseSchema):
    """Create practice session schema."""
    session_type: PracticeSessionType = PracticeSessionType.REVISE
    technology_id: Optional[UUID] = None
    total_questions: int = Field(10, ge=1, le=100)


class PracticeSessionResponse(BaseSchema):
    """Practice session response schema."""
    id: UUID
    user_id: UUID
    technology_id: Optional[UUID] = None
    session_type: PracticeSessionType
    total_questions: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    score: Optional[int] = None
    status: PracticeSessionStatus


class PracticeAnswerCreate(BaseSchema):
    """Create practice answer schema."""
    session_id: UUID
    question_id: UUID
    submitted_answer: str
    self_rating: int = Field(1, ge=1, le=5)
    is_correct: bool


class PracticeAnswerResponse(BaseSchema):
    """Practice answer response schema."""
    id: UUID
    session_id: UUID
    question_id: UUID
    submitted_answer: str
    self_rating: int
    is_correct: bool
    feedback: Optional[str] = None
    answered_at: datetime


# ============================================================
# Progress Tracking Schemas
# ============================================================


class QuestionProgressResponse(BaseSchema):
    """Question progress response schema."""
    id: UUID
    user_id: UUID
    question_id: UUID
    status: QuestionProgressStatus
    confidence_level: int
    revision_count: int
    last_reviewed_at: Optional[datetime] = None


# ============================================================
# API Response Wrappers
# ============================================================


class APIResponse(BaseSchema):
    """Generic API response wrapper."""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None


class ErrorResponse(BaseSchema):
    """Error response schema."""
    error: str
    detail: str
    path: Optional[str] = None
    method: Optional[str] = None


# ============================================================
# Backwards-compatible aliases
# ============================================================

Token = TokenResponse
TokenPayload = TokenData
TechnologyRead = TechnologyResponse
CategoryRead = CategoryResponse
TopicRead = TopicResponse
QuestionRead = QuestionResponse