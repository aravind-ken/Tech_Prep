"""
Main entry point for TechPrep AI Backend Application.
FastAPI application configuration with middleware, routes, and lifecycle events.
"""

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import (
    TechPrepAPIError,
    NotFoundError,
    BadRequestError,
    ForbiddenError,
    UnauthorizedError,
)
from app.core.logging import logger, AuditLogger

# Import API routers
from app.api.v1.router import router as v1_router

# Import database
from app.core.db.session import engine, Base, create_tables, drop_tables


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="TechPrep AI - Technical Interview Preparation Portal",
    docs_url=None if settings.is_production else "/api/docs",
    redoc_url=None if settings.is_production else "/api/redoc",
    openapi_url=None if settings.is_production else "/api/openapi.json",
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time and audit logging to each request."""
    import time
    start_time = time.time()
    
    # Log incoming request
    logger.info(
        f"REQUEST: {request.method} {request.url.path} | "
        f"Client: {request.client.host if request.client else 'unknown'}"
    )
    
    response = await call_next(request)
    
    # Calculate processing time
    process_time = time.time() - start_time
    
    # Add processing time header
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Request-ID"] = str(id(response))
    
    # Log response
    logger.info(
        f"RESPONSE: {request.method} {request.url.path} | "
        f"Status: {response.status_code} | "
        f"Time: {process_time:.4f}s"
    )
    
    return response


# Exception handlers
@app.exception_handler(TechPrepAPIError)
async def api_exception_handler(request: Request, exc: TechPrepAPIError):
    """Handle custom API exceptions with consistent error format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "detail": exc.detail,
            "path": str(request.url.path),
            "method": request.method,
        },
        headers=exc.headers,
    )


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    """Handle 404 Not Found errors."""
    return JSONResponse(
        status_code=404,
        content={
            "error": "RESOURCE_NOT_FOUND",
            "detail": exc.detail,
            "path": str(request.url.path),
            "method": request.method,
        },
    )


@app.exception_handler(BadRequestError)
async def bad_request_handler(request: Request, exc: BadRequestError):
    """Handle 400 Bad Request errors."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "BAD_REQUEST",
            "detail": exc.detail,
            "path": str(request.url.path),
            "method": request.method,
        },
    )


@app.exception_handler(ForbiddenError)
async def forbidden_handler(request: Request, exc: ForbiddenError):
    """Handle 403 Forbidden errors."""
    return JSONResponse(
        status_code=403,
        content={
            "error": "FORBIDDEN",
            "detail": exc.detail,
            "path": str(request.url.path),
            "method": request.method,
        },
    )


@app.exception_handler(UnauthorizedError)
async def unauthorized_handler(request: Request, exc: UnauthorizedError):
    """Handle 401 Unauthorized errors."""
    return JSONResponse(
        status_code=401,
        content={
            "error": "UNAUTHORIZED",
            "detail": exc.detail,
            "path": str(request.url.path),
            "method": request.method,
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors with 500."""
    logger.error(
        f"UNEXPECTED ERROR: {exc} | Path: {request.url.path} | Method: {request.method}"
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "detail": "An unexpected error occurred",
            "path": str(request.url.path),
            "method": request.method,
        },
    )


# Include API routes
app.include_router(v1_router, prefix="/v1", tags=["TechPrep AI API v1"])


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info(f"Starting TechPrep AI v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    
    # Create database tables if they don't exist
    if settings.ENVIRONMENT in ["development", "testing"]:
        logger.info("Creating database tables...")
        create_tables()
        logger.info("Database tables created successfully")

        # Seed default admin and learner users on startup
        try:
            from app.seed.seed_data import seed_default_users
            from app.core.db.session import SessionLocal

            db = SessionLocal()
            try:
                seed_default_users(db)
            finally:
                db.close()
        except Exception as exc:
            logger.warning(f"Could not seed default users: {exc}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("Shutting down TechPrep AI application")


# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with basic API information."""
    return {
        "message": "Welcome to TechPrep AI",
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
        "health": "/health",
    }