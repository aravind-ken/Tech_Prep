"""
Security utilities for TechPrep AI application.
Handles password hashing with Argon2 and JWT token management.
"""

import hashlib
import secrets
import time
from typing import Optional, Tuple

# Import security settings from config
from app.core.config import settings, JWT_SECRET_KEY, ALGORITHM

# Secret used to sign JWTs (kept as a module-level name for helper functions below)
SECRET_KEY = JWT_SECRET_KEY

# Argon2 password hashing
def hash_password(password: str) -> str:
    """
    Hash a password using Argon2.
    
    Args:
        password: Plaintext password to hash
        
    Returns:
        Hashed password string
    """
    # Use Argon2 implementation
    import argon2
    hasher = argon2.PasswordHasher(
        memory_cost=65536,
        time_cost=3,
        parallelism=2,
        hash_len=32,
        salt_len=16,
        type=argon2.Type.ID
    )
    return hasher.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """
    Verify a password against its Argon2 hash.
    
    Args:
        password: Plaintext password to verify
        hashed: Stored hash to check against
        
    Returns:
        True if password matches, False otherwise
    """
    import argon2
    verify = argon2.PasswordHasher(
        memory_cost=65536,
        time_cost=3,
        parallelism=2,
        hash_len=32,
        salt_len=16,
        type=argon2.Type.ID
    )
    try:
        verify.verify(hashed, password)
        return True
    except argon2.exceptions.VerifyMismatchError:
        return False


def generate_csrf_token() -> str:
    """Generate a secure CSRF token."""
    return secrets.token_urlsafe(32)


def generate_jwt_token(subject: str, expires_minutes: int = 30) -> str:
    """
    Generate a JWT access token.
    
    Args:
        subject: Token subject (usually user ID or username)
        expires_minutes: Token expiration time in minutes
        
    Returns:
        Encoded JWT token string
    """
    import jwt
    import time
    
    issued_at = int(time.time())
    expires_at = issued_at + (expires_minutes * 60)
    
    to_encode = {
        "sub": subject,
        "iat": issued_at,
        "exp": expires_at,
        "type": "access"
    }
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_jwt_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded payload if valid, None if invalid/expired
    """
    import jwt
    import time
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_token_expiry_minutes(token: str) -> Optional[int]:
    """Get the remaining expiry time of a JWT token in minutes."""
    payload = decode_jwt_token(token)
    if payload is None:
        return None
    
    exp = payload.get("exp")
    if exp is None:
        return None
    
    current_time = int(time.time())
    remaining = exp - current_time
    return max(0, remaining // 60)


class SecurityHeaders:
    """Security response headers middleware."""
    
    @staticmethod
    def add_security_headers(headers: dict) -> dict:
        """Add standard security headers to response."""
        headers["X-Content-Type-Options"] = "nosniff"
        headers["X-Frame-Options"] = "DENY"
        headers["X-XSS-Protection"] = "1; mode=block"
        headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
        return headers