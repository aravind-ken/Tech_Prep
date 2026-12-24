"""Bookmark endpoints for TechPrep AI.
User bookmark functionality for questions.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any, List

from app.core.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models import Bookmark
from app.services import BookmarkService, QuestionService

bookmark_routes = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@bookmark_routes.post("/questions/{question_id}", response_model=Dict[str, Any])
async def toggle_bookmark(
    question_id: UUID,
    db: Session = Depends(get_db),
):
    """Toggle a bookmark for a question."""
    question_service = QuestionService()
    question = question_service.get_question(question_id)
    
    if question is None:
        raise NotFoundError("Question", str(question_id))
    
    service = BookmarkService()
    bookmark = service.toggle_bookmark(question_id, question_id)  # user_id placeholder
    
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