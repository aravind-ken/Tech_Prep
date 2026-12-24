"""
Logging configuration for TechPrep AI application.
Provides structured logging for audit and debugging purposes.
"""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional


# Configure logger
logger = logging.getLogger("techprep_ai")
logger.setLevel(logging.INFO)

# Console handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)

# File handler
try:
    file_handler = logging.FileHandler("techprep_ai.log")
    file_handler.setLevel(logging.DEBUG)
except Exception:
    file_handler = None

# Formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
console_handler.setFormatter(formatter)
if file_handler:
    file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
if file_handler:
    logger.addHandler(file_handler)


def get_logger(name: str = "techprep_ai") -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


class AuditLogger:
    """Structured audit logging for security and compliance."""
    
    @staticmethod
    def log_action(
        user_id: str,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        safe_metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log an audit trail entry.
        
        Args:
            user_id: The user who performed the action
            action: The action performed (create, update, delete, etc.)
            entity_type: Type of entity affected (user, technology, question, etc.)
            entity_id: ID of the entity affected
            safe_metadata: Safe metadata dictionary (no passwords, tokens, etc.)
        """
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "safe_metadata": safe_metadata or {},
        }
        logger.info(f"AUDIT: {json.dumps(log_entry)}")


class RequestLogger:
    """Request/response logging for debugging."""
    
    @staticmethod
    def log_request(
        method: str,
        path: str,
        user_id: Optional[str] = None,
        query_params: Optional[Dict] = None,
    ) -> None:
        """Log incoming request details."""
        logger.info(
            f"REQUEST: {method} {path} | User: {user_id} | Query: {query_params}"
        )
    
    @staticmethod
    def log_response(
        method: str,
        path: str,
        status_code: int,
        response_time: float,
        user_id: Optional[str] = None,
    ) -> None:
        """Log response details."""
        logger.info(
            f"RESPONSE: {method} {path} | Status: {status_code} | "
            f"Time: {response_time:.3f}s | User: {user_id}"
        )


# Performance timing decorator
def timing_decorator(func):
    """Decorator to log function execution time."""
    import functools
    import time
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        logger.debug(f"{func.__name__} executed in {execution_time:.4f}s")
        return result
    return wrapper