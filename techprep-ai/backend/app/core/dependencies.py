"""Dependencies for TechPrep AI application.
Provides common dependencies like database session and authentication.
"""

from functools import wraps
from typing import Callable, Optional

from fastapi import Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.db.session import get_db
from app.core.security import decode_jwt_token
from app.core.exceptions import UnauthorizedError, ForbiddenError
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """
    Dependencies that extracts and validates the current user from JWT token.
    
    This function:
    1. Extracts the Authorization header
    2. Validates the JWT token
    3. Returns the user object if valid
    
    Raises:
        UnauthorizedError: If token is missing or invalid
    """
    credentials_exception = UnauthorizedError("Could not validate credentials")
    
    # Extract token from Authorization header
    authorization: str | None = request.headers.get("Authorization")
    
    if authorization is None:
        raise credentials_exception
    
    if not authorization.startswith("Bearer "):
        raise credentials_exception
    
    token = authorization[7:]  # Remove "Bearer " prefix
    
    try:
        payload = decode_jwt_token(token)
        if payload is None:
            raise credentials_exception
        
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        
        # Get user from database
        user_repo = UserRepository(db)
        user = user_repo.get(user_id)
        
        if user is None:
            raise credentials_exception
        
        return user
        
    except Exception:
        raise credentials_exception


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Get the current active user.
    
    Raises:
        UnauthorizedError: If user is not active
    """
    if not current_user.is_active:
        raise UnauthorizedError("Inactive user account")
    return current_user


def get_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """
    Dependencies that ensures the current user is an admin.
    
    Raises:
        ForbiddenError: If user is not an admin
    """
    if current_user.role != UserRole.ADMIN:
        raise ForbiddenError("Admin access required")
    return current_user


class AuthRequired:
    """
    Decorator for requiring authentication on routes.
    """
    
    def __init__(self, roles: Optional[list[UserRole]] = None):
        self.roles = roles
    
    def __call__(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # This is used as a decorator, but FastAPI uses Depends
            # So this is just for documentation purposes
            return func(*args, **kwargs)
        return wrapper