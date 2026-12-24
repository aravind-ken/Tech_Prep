"""
Custom exceptions for TechPrep AI application.
Provides consistent error handling across the application.
"""

from typing import Any, Dict, List, Optional


class TechPrepAPIError(Exception):
    """Base exception for all API errors."""
    
    def __init__(
        self,
        detail: str,
        status_code: int = 400,
        error_code: str = "TECHPREP_ERROR",
        headers: Optional[Dict[str, str]] = None,
    ):
        self.detail = detail
        self.status_code = status_code
        self.error_code = error_code
        self.headers = headers or {}
        super().__init__(self.detail)
    
    def raise_http(self):
        """Raise this exception for use in endpoint handlers."""
        raise self


class NotFoundError(TechPrepAPIError):
    """404 - Resource not found."""
    
    def __init__(self, resource: str, resource_id: Any = None):
        message = f"{resource}" + (f" with id {resource_id}" if resource_id else "")
        super().__init__(
            detail=message,
            status_code=404,
            error_code="RESOURCE_NOT_FOUND",
        )


class BadRequestError(TechPrepAPIError):
    """400 - Bad request."""
    
    def __init__(self, detail: str = "Invalid request data"):
        super().__init__(
            detail=detail,
            status_code=400,
            error_code="BAD_REQUEST",
        )


class UnauthorizedError(TechPrepAPIError):
    """401 - Unauthorized access."""
    
    def __init__(self, detail: str = "Authentication required"):
        super().__init__(
            detail=detail,
            status_code=401,
            error_code="UNAUTHORIZED",
        )


class ForbiddenError(TechPrepAPIError):
    """403 - Forbidden access."""
    
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(
            detail=detail,
            status_code=403,
            error_code="FORBIDDEN",
        )


class ConflictError(TechPrepAPIError):
    """409 - Conflict (duplicate resource)."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=409,
            error_code="CONFLICT",
        )


class ValidationError(TechPrepAPIError):
    """422 - Validation error."""
    
    def __init__(self, detail: str, field: Optional[str] = None):
        super().__init__(
            detail=detail,
            status_code=422,
            error_code="VALIDATION_ERROR",
        )


class RateLimitError(TechPrepAPIError):
    """429 - Rate limit exceeded."""
    
    def __init__(self, detail: str = "Rate limit exceeded", retry_after: int = 60):
        super().__init__(
            detail=detail,
            status_code=429,
            error_code="RATE_LIMIT",
            headers={"Retry-After": str(retry_after)},
        )


class DatabaseError(TechPrepAPIError):
    """500 - Database error."""
    
    def __init__(self, detail: str = "Database operation failed"):
        super().__init__(
            detail=detail,
            status_code=500,
            error_code="DATABASE_ERROR",
        )


class AuthenticationError(TechPrepAPIError):
    """401 - Authentication specific errors."""
    
    def __init__(self, detail: str = "Invalid credentials"):
        super().__init__(
            detail=detail,
            status_code=401,
            error_code="AUTHENTICATION_ERROR",
        )


class PermissionError(TechPrepAPIError):
    """403 - Permission denied."""
    
    def __init__(self, detail: str = "You do not have permission to perform this action"):
        super().__init__(
            detail=detail,
            status_code=403,
            error_code="PERMISSION_DENIED",
        )