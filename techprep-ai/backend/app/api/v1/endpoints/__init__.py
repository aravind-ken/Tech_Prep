"""API endpoints for TechPrep AI v1.
Includes technology, category, topic, question, and auth endpoints.
"""

from app.api.v1.endpoints.auth import auth_router
from app.api.v1.endpoints.technologies import technology_routes
from app.api.v1.endpoints.categories import category_routes
from app.api.v1.endpoints.topics import topic_routes
from app.api.v1.endpoints.questions import question_routes
from app.api.v1.endpoints.bookmarks import bookmark_routes

__all__ = [
    "auth_router",
    "technology_routes",
    "category_routes",
    "topic_routes",
    "question_routes",
    "bookmark_routes",
]