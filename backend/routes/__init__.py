"""
API Routes for Mutual Aid & Resource Sharing Map
"""
from .users import router as users_router
from .posts import router as posts_router
from .messages import router as messages_router
from .categories import router as categories_router
from .auth import router as auth_router
from .health import router as health_router

__all__ = [
    "users_router",
    "posts_router",
    "messages_router",
    "categories_router",
    "auth_router",
    "health_router",
]
