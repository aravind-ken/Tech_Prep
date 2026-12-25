"""Auth endpoints for TechPrep AI.
User registration, login, logout, and password management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Body
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, Dict, Any
from pydantic import BaseModel

from app.core.config import settings
from app.core.db.session import get_db
from app.core.dependencies import get_current_active_user
from app.core.security import (
    generate_jwt_token,
    verify_password,
    hash_password,
    generate_csrf_token,
)
from app.core.exceptions import ConflictError, UnauthorizedError
from app.models import User, UserRole
from app.schemas import Token, TokenPayload
from app.repositories.user_repository import UserRepository

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])


class UserRegister(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: str
    password: str
    refresh_token: Optional[str] = None


@auth_router.post("/register", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserRegister = Body(...),
    db: Session = Depends(get_db),
):
    """Register a new user."""
    repo = UserRepository(db)
    
    # Check if email already exists
    existing_user = repo.get_by_email(user_data.email)
    if existing_user:
        raise ConflictError(f"Email {user_data.email} already registered")
    
    # Check if username already exists
    existing_username = repo.get_by_username(user_data.username)
    if existing_username:
        raise ConflictError(f"Username {user_data.username} already taken")
    
    # Create user
    hashed_password = hash_password(user_data.password)
    user = repo.create(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        role=UserRole.LEARNER,
    )
    
    return {
        "id": str(user.id),
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
    }


@auth_router.post("/login", response_model=Dict[str, Any])
async def login(
    response: Response,
    user_data: UserLogin = Body(...),
    db: Session = Depends(get_db),
):
    """Authenticate a user and return tokens."""
    repo = UserRepository(db)
    
    user = repo.get_by_email(user_data.email)
    if not user:
        raise UnauthorizedError("Invalid email or password")
    
    if not verify_password(user_data.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    
    if not user.is_active:
        raise UnauthorizedError("User account is inactive")
    
    # Generate tokens
    access_token = generate_jwt_token(
        str(user.id), expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    
    # Set refresh token as HttpOnly cookie
    response.set_cookie(
        key="refresh_token",
        value=access_token,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )
    
    # Generate CSRF token
    csrf_token = generate_csrf_token()
    response.set_cookie(
        key="csrf_token",
        value=csrf_token,
        httponly=False,
        secure=settings.is_production,
        samesite="strict",
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
        },
    }


@auth_router.post("/logout")
async def logout(response: Response):
    """Logout a user by clearing cookies."""
    response.delete_cookie(key="refresh_token")
    response.delete_cookie(key="csrf_token")
    
    return {"message": "Logged out successfully"}


@auth_router.post("/refresh")
async def refresh_token(
    refresh_token: Optional[str] = None,
):
    """Refresh an access token using the refresh token cookie."""
    from app.core.security import decode_jwt_token
    
    if not refresh_token:
        raise UnauthorizedError("Refresh token not provided")
    
    payload = decode_jwt_token(refresh_token)
    if not payload:
        raise UnauthorizedError("Invalid or expired refresh token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError("Invalid token payload")
    
    # Generate new access token
    new_token = generate_jwt_token(user_id)
    
    return {
        "access_token": new_token,
        "token_type": "bearer",
    }


@auth_router.get("/me")
async def get_current_user(
    current_user: User = Depends(get_current_active_user),
):
    """Get the current authenticated user."""
    return {
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "is_active": current_user.is_active,
    }