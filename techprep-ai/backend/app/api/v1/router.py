"""
API Router for TechPrep AI v1 (continued).
Category, Topic, and Question routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import (
    NotFoundError,
    BadRequestError,
    ConflictError,
    ForbiddenError,
)

from app.models import User

# Import services
from app.services.category_service import CategoryService
from app.services.topic_service import TopicService
from app.services.question_service import QuestionService
from app.services.tag_service import TagService
from app.services.question_code_example_service import (
    QuestionCodeExampleService,
)
from app.services.question_followup_service import QuestionFollowupService
from app.services.question_reference_service import QuestionReferenceService

router = APIRouter(prefix="/v1", tags=["TechPrep AI API v1"])


# ============================================================
# Category Routes
# ============================================================

@router.post("/technologies/{technology_id}/categories", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create_category(
    technology_id: str,
    name: str,
    description: Optional[str] = None,
    visibility: str = "global",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new category under a technology."""
    service = CategoryService()
    technology_id_uuid = UUID(technology_id)
    
    # Verify technology exists and user has permission
    tech_service = TechnologyService()
    technology = tech_service.get_technology(technology_id_uuid)
    
    if technology is None:
        raise NotFoundError("Technology", technology_id).raise_http()
    
    # Check permissions - only owner or admin can create categories
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to create categories in this technology"
        ).raise_http()
    
    category = service.create_category(
        name=name,
        technology_id=technology_id_uuid,
        description=description,
        visibility=CategoryVisibility(visibility),
    )
    
    return {
        "id": str(category.id),
        "name": category.name,
        "description": category.description,
        "display_order": category.display_order,
        "visibility": category.visibility,
        "is_active": category.is_active,
    }


@router.get("/technologies/{technology_id}/categories", response_model=dict)
def list_categories(
    technology_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List categories for a technology."""
    service = CategoryService()
    technology_id_uuid = UUID(technology_id)
    
    # Verify technology exists
    tech_service = TechnologyService()
    technology = tech_service.get_technology(technology_id_uuid)
    
    if technology is None:
        raise NotFoundError("Technology", technology_id).raise_http()
    
    # Check permissions
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to this technology's categories"
        ).raise_http()
    
    categories = service.get-categories-by-technology(technology_id_uuid)
    
    return {
        "categories": [
            {
                "id": str(c.id),
                "name": c.name,
                "description": c.description,
                "display_order": c.display_order,
                "visibility": c.visibility,
                "is_active": c.is_active,
            }
            for c in categories
        ],
        "total": len(categories),
    }


@router.get("/categories/{category_id}", response_model=dict)
def get_category(
    category_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific category by ID."""
    service = CategoryService()
    category = service.get_category(UUID(category_id))
    
    if category is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    return {
        "id": str(category.id),
        "name": category.name,
        "description": category.description,
        "display_order": category.display_order,
        "visibility": category.visibility,
        "is_active": category.is_active,
        "technology_id": str(category.technology_id),
    }


@router.put("/categories/{category_id}", response_model=dict)
def update_category(
    category_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    visibility: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a category."""
    service = CategoryService()
    category = service.get_category(UUID(category_id))
    
    if category is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    # Check permissions - only owner of technology or admin
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to update this category"
        ).raise_http()
    
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if description is not None:
        update_data["description"] = description
    if visibility is not None:
        update_data["visibility"] = CategoryVisibility(visibility)
    
    updated = service.update_category(UUID(category_id), **update_data)
    
    if updated is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    return {
        "id": str(updated.id),
        "name": updated.name,
        "description": updated.description,
        "display_order": updated.display_order,
        "visibility": updated.visibility,
        "is_active": updated.is_active,
    }


@router.delete("/categories/{category_id}")
def archive_category(
    category_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Archive a category."""
    service = CategoryService()
    category = service.get_category(UUID(category_id))
    
    if category is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    # Check permissions
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to archive this category"
        ).raise_http()
    
    archived = service.archive_category(UUID(category_id))
    
    if archived is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    return {
        "message": "Category archived successfully",
        "category_id": category_id,
    }


@router.post("/categories/{category_id}/restore")
def restore_category(
    category_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Restore an archived category."""
    service = CategoryService()
    restored = service.restore_category(UUID(category_id))
    
    if restored is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    return {
        "message": "Category restored successfully",
        "category_id": category_id,
    }


# ============================================================
# Topic Routes
# ============================================================

@router.post("/categories/{category_id}/topics", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create_topic(
    category_id: str,
    name: str,
    description: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new topic under a category."""
    service = TopicService()
    category_id_uuid = UUID(category_id)
    
    # Verify category exists and user has permission
    category_service = CategoryService()
    category = category_service.get-category(category_id_uuid)
    
    if category is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    # Check permissions - only owner of technology or admin
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to create topics in this category"
        ).raise_http()
    
    topic = service.create_topic(
        name=name,
        category_id=category_id_uuid,
        description=description,
    )
    
    return {
        "id": str(topic.id),
        "name": topic.name,
        "description": topic.description,
        "display_order": topic.display_order,
        "is_active": topic.is_active,
    }


@router.get("/categories/{category_id}/topics", response_model=dict)
def list_topics(
    category_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List topics for a category."""
    service = TopicService()
    category_id_uuid = UUID(category_id)
    
    # Verify category exists
    category_service = CategoryService()
    category = category_service.get-category(category_id_uuid)
    
    if category is None:
        raise NotFoundError("Category", category_id).raise_http()
    
    # Check permissions
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to this category's topics"
        ).raise_http()
    
    topics = service.get-topics-by-category(category_id_uuid)
    
    return {
        "topics": [
            {
                "id": str(t.id),
                "name": t.name,
                "description": t.description,
                "display_order": t.display_order,
                "is_active": t.is_active,
            }
            for t in topics
        ],
        "total": len(topics),
    }


@router.get("/topics/{topic_id}", response_model=dict)
def get_topic(
    topic_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific topic by ID."""
    service = TopicService()
    topic = service.get_topic(UUID(topic_id))
    
    if topic is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    return {
        "id": str(topic.id),
        "name": topic.name,
        "description": topic.description,
        "display_order": topic.display_order,
        "is_active": topic.is_active,
        "category_id": str(topic.category_id),
    }


@router.put("/topics/{topic_id}", response_model=dict)
def update_topic(
    topic_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a topic."""
    service = TopicService()
    topic = service.get_topic(UUID(topic_id))
    
    if topic is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(topic.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to update this topic"
        ).raise_http()
    
    updated = service.update_topic(UUID(topic_id), name=name, description=description)
    
    if updated is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    return {
        "id": str(updated.id),
        "name": updated.name,
        "description": updated.description,
        "display_order": updated.display_order,
        "is_active": updated.is_active,
    }


@router.delete("/topics/{topic_id}")
def archive_topic(
    topic_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Archive a topic."""
    service = TopicService()
    topic = service.get_topic(UUID(topic_id))
    
    if topic is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(topic.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to archive this topic"
        ).raise_http()
    
    archived = service.archive_topic(UUID(topic_id))
    
    if archived is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    return {
        "message": "Topic archived successfully",
        "topic_id": topic_id,
    }


@router.post("/topics/{topic_id}/restore")
def restore_topic(
    topic_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Restore an archived topic."""
    service = TopicService()
    restored = service.restore_topic(UUID(topic_id))
    
    if restored is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    return {
        "message": "Topic restored successfully",
        "topic_id": topic_id,
    }


# ============================================================
# Question Routes
# ============================================================

@router.post("/topics/{topic_id}/questions", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create-question(
    topic_id: str,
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new question under a topic."""
    service = QuestionService()
    topic_id_uuid = UUID(topic_id)
    
    # Verify topic exists and user has permission
    topic_service = TopicService()
    topic = topic_service.get_topic(topic_id_uuid)
    
    if topic is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    # Check permissions - only owner of technology or admin can create questions
    category_service = CategoryService()
    category = category_service.get-category(topic.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to create questions in this topic"
        ).raise_http()
    
    question_obj = service.create_question(
        topic_id=topic_id_uuid,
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
        created_by=current_user.id if current_user.role == UserRole.LEARNER else None,
    )
    
    return {
        "id": str(question_obj.id),
        "question": question_obj.question[:100] + ("..." if len(question_obj.question) > 100 else ""),
        "short_answer": question_obj.short_answer[:100] + ("..." if len(question_obj.short_answer or "") > 100) if question_obj.short_answer else None,
        "detailed_answer": question_obj.detailed_answer[:200] + ("..." if len(question_obj.detailed_answer or "") > 200) if question_obj.detailed_answer else None,
        "difficulty": question_obj.difficulty,
        "question_type": question_obj.question_type,
        "status": question_obj.status,
        "visibility": question_obj.visibility,
        "is_frequently_asked": question_obj.is_frequently_asked,
        "estimated_reading_minutes": question_obj.estimated_reading_minutes,
    }


@router.get("/topics/{topic_id}/questions", response_model=dict)
def list-questions(
    topic_id: str,
    difficulty: Optional[DifficultyLevel] = None,
    status: Optional[QuestionStatus] = None,
    visibility: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List questions for a topic."""
    service = QuestionService()
    topic_id_uuid = UUID(topic_id)
    
    # Verify topic exists
    topic_service = TopicService()
    topic = topic_service.get_topic(topic_id_uuid)
    
    if topic is None:
        raise NotFoundError("Topic", topic_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(topic.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    # For learners, only show published/global questions
    # For admins, show all questions
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        # Learner - show only published global questions
        visibility_filter = "global"
        status_filter = QuestionStatus.PUBLISHED
    else:
        # Admin - show all
        visibility_filter = visibility or "global"
        status_filter = status or QuestionStatus.PUBLISHED
    
    questions = service.get-questions-by-topic(topic_id_uuid)
    
    # Filter by difficulty and status if specified
    filtered_questions = []
    for q in questions:
        # Apply visibility filter
        if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
            if q.visibility != "global" or q.status != QuestionStatus.PUBLISHED:
                continue
        
        # Apply difficulty filter
        if difficulty and q.difficulty != difficulty:
            continue
        
        # Apply status filter
        if status_filter and q.status != status_filter:
            continue
        
        filtered_questions.append(q)
    
    return {
        "questions": [
            {
                "id": str(q.id),
                "question": q.question[:100] + ("..." if len(q.question) > 100 else ""),
                "short_answer": q.short_answer[:100] + ("..." if len(q.short_answer or "") > 100) if q.short_answer else None,
                "detailed_answer": q.detailed_answer[:200] + ("..." if len(q.detailed_answer or "") > 200) if q.detailed_answer else None,
                "difficulty": q.difficulty,
                "question_type": q.question_type,
                "status": q.status,
                "visibility": q.visibility,
                "is_frequently_asked": q.is_frequently_asked,
                "estimated_reading_minutes": q.estimated_reading_minutes,
                "difficulty_level": q.difficulty.value,
            }
            for q in filtered_questions
        ],
        "total": len(filtered_questions),
        "topic_id": topic_id,
    }


@router.get("/questions/{question_id}", response_model=dict)
def get-question(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific question by ID."""
    service = QuestionService()
    question = service.get_question(UUID(question_id))
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions - learners can only see published/global questions
    if question.visibility == "private" and question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to this private question"
        ).raise_http()
    
    # Get related data
    topic_service = TopicService()
    topic = topic_service.get-topic(str(question.topic_id))
    
    category_service = CategoryService()
    category = category_service.get-category(str(topic.category_id))
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(str(category.technology_id))
    
    return {
        "id": str(question.id),
        "topic_id": str(question.topic_id),
        "question": question.question,
        "short_answer": question.short_answer,
        "detailed_answer": question.detailed_answer,
        "practical_example": question.practical_example,
        "real_world_use_case": question.real_world_use_case,
        "common_mistakes": question.common_mistakes,
        "difficulty": question.difficulty,
        "question_type": question.question_type,
        "experience_level": question.experience_level,
        "estimated_reading_minutes": question.estimated_reading_minutes,
        "status": question.status,
        "is_frequently_asked": question.is_frequently_asked,
        "visibility": question.visibility,
        "created_by": str(question.created_by) if question.created_by else None,
        "topic_name": topic.name if topic else None,
        "category_name": category.name if category else None,
        "technology_name": technology.name if technology else None,
        "created_at": question.created_at.isoformat() if question.created_at else None,
        "updated_at": question.updated_at.isoformat() if question.updated_at else None,
    }


@router.put("/questions/{question_id}", response_model=dict)
def update-question(
    question_id: str,
    difficulty: Optional[DifficultyLevel] = None,
    status: Optional[QuestionStatus] = None,
    is_frequently_asked: Optional[bool] = None,
    visibility: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a question."""
    service = QuestionService()
    question = service.get_question(UUID(question_id))
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions - only owner or admin can update questions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to update this question"
        ).raise_http()
    
    update_data = {}
    if difficulty is not None:
        update_data["difficulty"] = difficulty
    if status is not None:
        update_data["status"] = status
    if is_frequently_asked is not None:
        update_data["is_frequently_asked"] = is_frequently_asked
    if visibility is not None:
        update_data["visibility"] = visibility
    
    updated = service.update_question(UUID(question_id), **update_data)
    
    if updated is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    return {
        "id": str(updated.id),
        "question": updated.question[:100] + ("..." if len(updated.question) > 100 else ""),
        "difficulty": updated.difficulty,
        "status": updated.status,
        "is_frequently_asked": updated.is_frequently_asked,
        "visibility": updated.visibility,
    }


@router.delete("/questions/{question_id}")
def archive-question(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Archive a question."""
    service = QuestionService()
    question = service.get_question(UUID(question_id))
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions - only owner or admin can archive questions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to archive this question"
        ).raise_http()
    
    archived = service.archive_question(UUID(question_id))
    
    if archived is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    return {
        "message": "Question archived successfully",
        "question_id": question_id,
    }


@router.post("/questions/{question_id}/restore")
def restore-question(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Restore an archived question."""
    service = QuestionService()
    restored = service.restore_question(UUID(question_id))
    
    if restored is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    return {
        "message": "Question restored successfully",
        "question_id": question_id,
    }


@router.post("/questions/{question_id}/toggle-frequently-asked")
def toggle-frequently-asked(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Toggle the frequently asked flag on a question."""
    service = QuestionService()
    toggled = service.toggle-frequently-asked(UUID(question_id))
    
    if toggled is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    return {
        "id": str(toggled.id),
        "is_frequently_asked": toggled.is_frequently_asked,
    }


# ============================================================
# Code Example Routes
# ============================================================

@router.post("/questions/{question_id}/code-examples", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create-code-example(
    question_id: str,
    language: str,
    title: str,
    source_code: str,
    expected_output: Optional[str] = None,
    explanation: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a code example for a question."""
    service = QuestionCodeExampleService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists and user has permission
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to add code examples to this question"
        ).raise_http()
    
    code_example = service.create-code-example(
        question_id=question_id_uuid,
        language=language,
        title=title,
        source_code=source_code,
        expected_output=expected_output,
        explanation=explanation,
    )
    
    return {
        "id": str(code_example.id),
        "language": code_example.language,
        "title": code_example.title,
        "source_code": code_example.source_code[:200] + ("..." if len(code_example.source_code) > 200) if code_example.source_code else None,
        "expected_output": code_example.expected_output,
        "explanation": code_example.explanation,
        "display_order": code_example.display_order,
    }


@router.get("/questions/{question_id}/code-examples", response_model=dict)
def list-code-examples(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List code examples for a question."""
    service = QuestionCodeExampleService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to code examples for this question"
        ).raise_http()
    
    examples = service.get-code-examples-by-question(question_id_uuid)
    
    return {
        "code_examples": [
            {
                "id": str(e.id),
                "language": e.language,
                "title": e.title,
                "expected_output": e.expected_output,
                "explanation": e.explanation,
                "display_order": e.display_order,
            }
            for e in examples
        ],
        "total": len(examples),
    }


# ============================================================
# Follow-up Question Routes
# ============================================================

@router.post("/questions/{question_id}/followups", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create-followup(
    question_id: str,
    followup_question: str,
    followup_answer: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a follow-up question."""
    service = QuestionFollowupService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists and user has permission
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to add follow-ups to this question"
        ).raise_http()
    
    followup = service.create-followup(
        question_id=question_id_uuid,
        followup_question=followup_question,
        followup_answer=followup_answer,
    )
    
    return {
        "id": str(followup.id),
        "followup_question": followup_question[:100] + ("..." if len(followup_question) > 100 else ""),
        "followup_answer": followup_answer[:100] + ("..." if len(followup_answer or "") > 100) if followup_answer else None,
        "display_order": followup.display_order,
    }


@router.get("/questions/{question_id}/followups", response_model=dict)
def list-followups(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List follow-up questions for a question."""
    service = QuestionFollowupService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to follow-ups for this question"
        ).raise_http()
    
    followups = service.get-followups-by-question(question_id_uuid)
    
    return {
        "followups": [
            {
                "id": str(f.id),
                "followup_question": f.followup_question[:100] + ("..." if len(f.followup_question) > 100 else ""),
                "followup_answer": f.followup_answer[:100] + ("..." if len(f.followup_answer or "") > 100) if f.followup_answer else None,
                "display_order": f.display_order,
            }
            for f in followups
        ],
        "total": len(followups),
    }


# ============================================================
# Tag Routes
# ============================================================

@router.post("/tags", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create-tag(
    name: str,
    slug: str,
    owner_id: Optional[UUID] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new tag."""
    service = TagService()
    
    # Default owner to current user if not specified
    if owner_id is None:
        owner_id = current_user.id
    
    tag = service.create_tag(
        name=name,
        slug=slug,
        owner_id=owner_id,
    )
    
    return {
        "id": str(tag.id),
        "name": tag.name,
        "slug": tag.slug,
        "owner_id": str(tag.owner_id) if tag.owner_id else None,
        "is_active": tag.is_active,
    }


@router.get("/tags", response_model=dict)
def list-tags(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    global_only: bool = False,
):
    """List tags."""
    service = TagService()
    
    if global_only:
        tags = service.get-global-tags()
    else:
        # Get tags for current user or global tags
        tags = service.get-tags-by-user(current_user.id)
    
    return {
        "tags": [
            {
                "id": str(t.id),
                "name": t.name,
                "slug": t.slug,
                "owner_id": str(t.owner_id) if t.owner_id else None,
                "is_active": t.is_active,
            }
            for t in tags
        ],
        "total": len(tags),
    }


@router.post("/questions/{question_id}/tags", response_model=dict)
def add-tag-to-question(
    question_id: str,
    tag_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a tag to a question."""
    service = QuestionTagService()
    question_id_uuid = UUID(question_id)
    tag_id_uuid = UUID(tag_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to add tags to this question"
        ).raise_http()
    
    # Check if tag exists and belongs to user or is global
    tag_service = TagService()
    tag = tag_service.get-tag(tag_id_uuid)
    
    if tag is None:
        raise NotFoundError("Tag", tag_id).raise_http()
    
    # Allow if tag is global (no owner) or belongs to user
    if tag.owner_id is not None and tag.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to use this tag"
        ).raise_http()
    
    # Add tag to question
    result = service.add-tag-to-question(question_id_uuid, tag_id_uuid)
    
    return {
        "message": "Tag added to question successfully",
        "question_id": question_id,
        "tag_id": tag_id,
    }


@router.delete("/questions/{question_id}/tags/{tag_id}")
def remove-tag-from-question(
    question_id: str,
    tag_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a tag from a question."""
    service = QuestionTagService()
    question_id_uuid = UUID(question_id)
    tag_id_uuid = UUID(tag_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to remove tags from this question"
        ).raise_http()
    
    # Remove tag from question
    result = service.remove-tag-from-question(question_id_uuid, tag_id_uuid)
    
    if not result:
        raise NotFoundError("Tag-Question relationship", "not found").raise_http()
    
    return {
        "message": "Tag removed from question successfully",
        "question_id": question_id,
        "tag_id": tag_id,
    }


# ============================================================
# Question Reference Routes
# ============================================================

@router.post("/questions/{question_id}/references", 
             response_model=dict, 
             status_code=status.HTTP_201_CREATED)
def create-reference(
    question_id: str,
    title: str,
    source_url: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a reference for a question."""
    service = QuestionReferenceService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists and user has permission
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to add references to this question"
        ).raise_http()
    
    reference = service.create-reference(
        question_id=question_id_uuid,
        title=title,
        source_url=source_url,
    )
    
    return {
        "id": str(reference.id),
        "title": reference.title,
        "source_url": reference.source_url,
        "verified_at": reference.verified_at.isoformat() if reference.verified_at else None,
    }


@router.get("/questions/{question_id}/references", response_model=dict)
def list-references(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List references for a question."""
    service = QuestionReferenceService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    category_service = CategoryService()
    category = category_service.get-category(question.category_id)
    
    tech_service = TechnologyService()
    technology = tech_service.get_technology(category.technology_id)
    
    if technology.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to references for this question"
        ).raise_http()
    
    references = service.get-references-by-question(question_id_uuid)
    
    return {
        "references": [
            {
                "id": str(r.id),
                "title": r.title,
                "source_url": r.source_url,
                "verified_at": r.verified_at.isoformat() if r.verified_at else None,
            }
            for r in references
        ],
        "total": len(references),
    }


# ============================================================
# Question Progress Routes
# ============================================================

@router.post("/questions/{question_id}/progress", 
             response_model=dict)
def update-progress(
    question_id: str,
    status: QuestionProgressStatus,
    confidence_level: int = 1,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update question progress."""
    service = QuestionProgressService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions - users can only track their own progress
    if question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to track progress for this question"
        ).raise_http()
    
    progress = service.update-progress(
        user_id=current_user.id,
        question_id=question_id_uuid,
        status=status,
        confidence_level=confidence_level,
    )
    
    return {
        "id": str(progress.id),
        "user_id": str(progress.user_id),
        "question_id": str(progress.question_id),
        "status": progress.status,
        "confidence_level": progress.confidence_level,
        "revision_count": progress.revision_count,
        "last_reviewed_at": progress.last_reviewed_at.isoformat() if progress.last_reviewed_at else None,
        "next_review_at": progress.next_review_at.isoformat() if progress.next_review_at else None,
        "completed_at": progress.completed_at.isoformat() if progress.completed_at else None,
    }


@router.get("/questions/{question_id}/progress", response_model=dict)
def get-progress(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get question progress."""
    service = QuestionProgressService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Check permissions
    if question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to view progress for this question"
        ).raise_http()
    
    progress = service.get-progress-by-user-question(current_user.id, question_id_uuid)
    
    if progress is None:
        # Return default progress
        return {
            "id": None,
            "user_id": str(current_user.id),
            "question_id": question_id,
            "status": QuestionProgressStatus.NOT_STARTED,
            "confidence_level": 1,
            "revision_count": 0,
            "last_reviewed_at": None,
            "next_review_at": None,
            "completed_at": None,
        }
    
    return {
        "id": str(progress.id),
        "user_id": str(progress.user_id),
        "question_id": str(progress.question_id),
        "status": progress.status,
        "confidence_level": progress.confidence_level,
        "revision_count": progress.revision_count,
        "last_reviewed_at": progress.last_reviewed_at.isoformat() if progress.last_reviewed_at else None,
        "next_review_at": progress.next_review_at.isoformat() if progress.next_review_at else None,
        "completed_at": progress.completed_at.isoformat() if progress.completed_at else None,
    }


# ============================================================
# Bookmark Routes
# ============================================================

@router.post("/questions/{question_id}/bookmarks", 
             response_model=dict)
def toggle-bookmark(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Toggle a bookmark for a question."""
    service = BookmarkService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Users can bookmark any accessible question
    # Check if question is accessible to user
    if question.visibility == "private" and question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have access to bookmark this private question"
        ).raise_http()
    
    bookmark = service.toggle-bookmark(current_user.id, question_id_uuid)
    
    if bookmark is None:
        return {
            "message": "Bookmark removed",
            "question_id": question_id,
            "is_bookmarked": False,
        }
    
    return {
        "message": "Question bookmarked successfully",
        "question_id": question_id,
        "is_bookmarked": True,
    }


@router.get("/bookmarks", response_model=dict)
def get-bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all bookmarks for a user."""
    service = BookmarkService()
    bookmarks = service.get-bookmarks-by-user(current_user.id)
    
    # Get question details for each bookmark
    question_service = QuestionService()
    questions = question_service.get-personal-questions(current_user.id)
    
    # Build bookmark list with question details
    bookmark_details = []
    for bookmark in bookmarks:
        # Find the associated question
        question = next((q for q in questions if str(q.id) == str(bookmark.question_id)), None)
        if question:
            bookmark_details.append({
                "id": str(bookmark.id),
                "question_id": str(bookmark.question_id),
                "question": question.question[:100] + ("..." if len(question.question) > 100 else ""),
                "created_at": bookmark.created_at.isoformat() if bookmark.created_at else None,
                "is_bookmarked": True,
            })
    
    return {
        "bookmarks": bookmark_details,
        "total": len(bookmark_details),
    }


# ============================================================
# User Note Routes
# ============================================================

@router.post("/questions/{question_id}/notes", 
             response_model=dict)
def create-note(
    question_id: str,
    note: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a private note to a question."""
    service = UserNoteService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Users can add notes to their own questions or global questions
    if question.visibility == "private" and question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to add notes to this private question"
        ).raise_http()
    
    note_obj = service.create-note(
        user_id=current_user.id,
        question_id=question_id_uuid,
        note=note,
    )
    
    return {
        "id": str(note_obj.id),
        "question_id": str(note_obj.question_id),
        "note": note_obj.note,
        "created_at": note_obj.created_at.isoformat() if note_obj.created_at else None,
        "updated_at": note_obj.updated_at.isoformat() if note_obj.updated_at else None,
    }


@router.get("/questions/{question_id}/notes", response_model=dict)
def get-note(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a note for a question."""
    service = UserNoteService()
    question_id_uuid = UUID(question_id)
    
    # Verify question exists
    question_service = QuestionService()
    question = question_service.get_question(question_id_uuid)
    
    if question is None:
        raise NotFoundError("Question", question_id).raise_http()
    
    # Users can only view their own notes
    if question.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "You do not have permission to view notes for this question"
        ).raise_http()
    
    note = service.get-note-by-user-question(current_user.id, question_id_uuid)
    
    if note is None:
        return {
            "id": None,
            "question_id": question_id,
            "note": "",
            "created_at": None,
            "updated_at": None,
        }
    
    return {
        "id": str(note.id),
        "question_id": str(note.question_id),
        "note": note.note,
        "created_at": note.created_at.isoformat() if note.created_at else None,
        "updated_at": note.updated_at.isoformat() if note.updated_at else None,
    }