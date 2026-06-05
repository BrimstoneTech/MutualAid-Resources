"""
Common Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Location(BaseModel):
    """Location with latitude and longitude"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")
    address: Optional[str] = Field(None, description="Human-readable address")
    
    class Config:
        json_schema_extra = {
            "example": {
                "latitude": 40.7128,
                "longitude": -74.0060,
                "address": "New York, NY"
            }
        }


class BoundingBox(BaseModel):
    """Bounding box for map queries"""
    min_latitude: float = Field(..., description="Minimum latitude")
    max_latitude: float = Field(..., description="Maximum latitude")
    min_longitude: float = Field(..., description="Minimum longitude")
    max_longitude: float = Field(..., description="Maximum longitude")


class PaginatedResponse(BaseModel):
    """Base paginated response"""
    items: list
    total: int
    page: int = 1
    page_size: int = 20
    total_pages: int = 1


class ErrorResponse(BaseModel):
    """Error response schema"""
    detail: str
    code: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Not found",
                "code": "NOT_FOUND"
            }
        }
