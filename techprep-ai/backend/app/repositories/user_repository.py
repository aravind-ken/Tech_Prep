"""User repository for TechPrep AI application.
Provides database operations for User model.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models import User, UserRole
from app.core.exceptions import NotFoundError


class UserRepository:
    """Repository for User database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, user_id: UUID) -> Optional[User]:
        """Get a user by ID."""
        stmt = select(User).where(User.id == user_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get a user by email."""
        stmt = select(User).where(User.email == email.lower())
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get a user by username."""
        stmt = select(User).where(User.username == username)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination."""
        stmt = select(User).offset(skip).limit(limit)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def get_by_role(self, role: UserRole) -> List[User]:
        """Get users by role."""
        stmt = select(User).where(User.role == role)
        result = self.db.execute(stmt)
        return result.scalars().all()
    
    def create(
        self,
        username: str,
        email: str,
        password_hash: str,
        full_name: Optional[str] = None,
        role: UserRole = UserRole.LEARNER,
    ) -> User:
        """Create a new user."""
        user = User(
            username=username,
            email=email.lower(),
            password_hash=password_hash,
            full_name=full_name,
            role=role,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update(self, user_id: UUID, **kwargs) -> Optional[User]:
        """Update a user."""
        user = self.get(user_id)
        if user is None:
            return None
        
        for field, value in kwargs.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        user = self.get(user_id)
        if user is None:
            return False
        
        self.db.delete(user)
        self.db.commit()
        return True
    
    def change_password(
        self, user_id: UUID, current_password: str, new_password_hash: str
    ) -> bool:
        """Change user password after verifying current password."""
        from app.core.security import verify_password
        
        user = self.get(user_id)
        if user is None:
            return False
        
        if not verify_password(current_password, user.password_hash):
            return False
        
        user.password_hash = new_password_hash
        self.db.add(user)
        self.db.commit()
        return True