"""
Health check endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from models.database import get_db
from typing import Dict, Any

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/", summary="Health Check")
async def health_check() -> Dict[str, Any]:
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": "Mutual Aid & Resource Sharing Map",
        "version": "1.0.0"
    }


@router.get("/db", summary="Database Health Check")
async def db_health_check(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    """Check database connectivity."""
    try:
        # Test database connection
        result = await db.execute("SELECT 1")
        await result.scalar()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
