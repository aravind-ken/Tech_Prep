"""Bookmark endpoints for TechPrep AI.
User bookmark functionality for questions.
"""

from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundError
from app.models import User
from app.services import BookmarkService, QuestionService

bookmark_routes = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@bookmark_routes.post("/questions/{question_id}", response_model=Dict[str, Any])
async def toggle_bookmark(
    question_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Toggle a bookmark for a question."""
    question_service = QuestionService()
    question = question_service.get_question(question_id)
    if question is None:
        raise NotFoundError("Question", str(question_id))

    service = BookmarkService()
    bookmark = service.toggle_bookmark(current_user.id, question_id)
    if bookmark is None:
        return {
            "message": "Bookmark removed",
            "question_id": str(question_id),
            "is_bookmarked": False,
        }

    return {
        "message": "Question bookmarked successfully",
        "question_id": str(question_id),
        "is_bookmarked": True,
    }


@bookmark_routes.get("/me", response_model=Dict[str, Any])
async def get_my_bookmarks(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get all bookmarks for the currently authenticated user."""
    service = BookmarkService()
    bookmarks = service.get_bookmarks_by_user(current_user.id)
    return {
        "bookmarks": [
            {
                "id": str(b.id),
                "question_id": str(b.question_id),
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in bookmarks
        ],
        "total": len(bookmarks),
    }


@bookmark_routes.get("/my-bookmarks/{user_id}", response_model=Dict[str, Any])
async def get_bookmarks(
    user_id: UUID,
    db: Session = Depends(get_db),
):
    """Get all bookmarks for a user."""
    service = BookmarkService()
    bookmarks = service.get_bookmarks_by_user(user_id)
    return {
        "bookmarks": [
            {
                "id": str(b.id),
                "question_id": str(b.question_id),
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in bookmarks
        ],
        "total": len(bookmarks),
    }
