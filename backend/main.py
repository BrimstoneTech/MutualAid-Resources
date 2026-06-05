"""
Mutual Aid & Resource Sharing Map - FastAPI Backend
Main application file
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

# Import routers
from routes.auth import router as auth_router, get_current_user, get_optional_current_user
from routes.health import router as health_router
from routes.users import router as users_router
from routes.posts import router as posts_router
from routes.messages import router as messages_router
from routes.categories import router as categories_router

# Import models and database
from models.database import Base, engine, init_postgis
from models.category import Category, DEFAULT_CATEGORIES
from models.user import User
from models.post import Post, PostImage
from models.message import Message, Conversation

from config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Lifespan manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Mutual Aid & Resource Sharing Map backend...")
    
    # Initialize PostGIS
    await init_postgis()
    logger.info("PostGIS extension initialized")
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created")
        
        # Seed default categories
        result = await conn.execute(select(Category))
        existing = result.scalar_one_or_none()
        
        if not existing:
            for cat_data in DEFAULT_CATEGORIES:
                category = Category(**cat_data)
                conn.add(category)
            await conn.commit()
            logger.info("Default categories seeded")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Mutual Aid & Resource Sharing Map backend...")


# Create FastAPI app
app = FastAPI(
    title="Mutual Aid & Resource Sharing Map",
    description="A hyperlocal, self-hosted platform for neighbors to share resources and help each other.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.SOCKET_CORS_ORIGINS + [settings.FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(posts_router)
app.include_router(messages_router)
app.include_router(categories_router)


# Global exception handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors."""
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "message": "Validation error"
        },
    )


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "name": "Mutual Aid & Resource Sharing Map",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# Import select for startup check
from sqlalchemy import select


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info"
    )
