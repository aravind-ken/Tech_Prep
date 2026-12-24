"""
Dependencies for TechPrep AI API.
Provides database sessions, authentication, and user context.
"""

from typing import Generator, Optional
from sqlalchemy.orm import Session

from app.core.db.session import get_db, SessionLocal
from app.core.security import (
    SecurityHeaders,
    verify_password,
    generate_jwt_token,
    decode_jwt_token,
    get_token_expiry_minutes,
)
from app.core.exceptions import (
    NotFoundError,
    UnauthorizedError,
    ForbiddenError,
    AuthenticationError,
)
from app.models import User


def get_current_user(
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    This reads the token from the Authorization header or from refresh token cookies.
    For now, this is a placeholder - full auth integration will be implemented
    with proper token extraction.
    """
    # This will be implemented with proper JWT extraction from cookies/headers
    # For now, return a default user or raise authentication error
    # The actual implementation will depend on how the frontend sends the token
    
    # TODO: Implement proper JWT token extraction
    # - Read token from Authorization header: "Bearer <token>"
    # - Or read from refresh token HttpOnly cookie
    # - Decode and validate the token
    # - Fetch user from database
    # - Return user object or raise UnauthorizedError
    
    # Placeholder - in production, this would extract and validate the token
    raise NotImplementedError(
        "Authentication dependency not fully implemented yet. "
        "Please implement JWT token extraction from headers/cookies."
    )


def get_optional_user(
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Dependency to get optional current user (for public endpoints).
    Returns None if not authenticated.
    """
    # Similar to get_current_user but returns None instead of raising error
    raise NotImplementedError(
        "Optional auth dependency not fully implemented yet."
    )


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency to require admin role.
    Raises ForbiddenError if user is not admin.
    """
    if current_user.role != UserRole.ADMIN:
        raise ForbiddenError(
            "Admin access required for this operation"
        ).raise_http()
    return current_user


def require_learner_or_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency to require learner or admin role.
    """
    if current_user.role not in [UserRole.LEARNER, UserRole.ADMIN]:
        raise ForbiddenError(
            "Learner or admin access required for this operation"
        ).raise_http()
    return current_user


# Response headers middleware
def add_security_headers(headers: dict) -> dict:
    """Add security headers to response."""
    return SecurityHeaders.add_security_headers(headers)