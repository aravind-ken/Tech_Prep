"""API Router for TechPrep AI v1.
Aggregates all endpoint routers for Technologies, Categories, Topics, Questions, and Auth.
"""

from fastapi import APIRouter

# Import endpoint routers
from app.api.v1.endpoints.auth import auth_router
from app.api.v1.endpoints.technologies import technology_routes
from app.api.v1.endpoints.categories import category_routes
from app.api.v1.endpoints.topics import topic_routes
from app.api.v1.endpoints.questions import question_routes
from app.api.v1.endpoints.bookmarks import bookmark_routes
from app.api.v1.endpoints.practice import practice_routes

# Create main v1 router
router = APIRouter(tags=["TechPrep AI API v1"])

# Include all endpoint routers
router.include_router(technology_routes)
router.include_router(category_routes)
router.include_router(topic_routes)
router.include_router(question_routes)
router.include_router(auth_router)
router.include_router(bookmark_routes)
router.include_router(practice_routes)

# Additional routes that need to be added
# Will be added as endpoints are implemented

__all__ = ["router"]