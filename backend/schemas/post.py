"""
Post Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
from .common import Location


class PostType(str, Enum):
    OFFER = "offer"
    REQUEST = "request"


class PostStatus(str, Enum):
    ACTIVE = "active"
    CLAIMED = "claimed"
    COMPLETED = "completed"
    EXPIRED = "expired"
    DELETED = "deleted"


class PostBase(BaseModel):
    """Base post schema"""
    title: str = Field(..., min_length=3, max_length=100, description="Post title")
    description: Optional[str] = Field(None, max_length=2000, description="Post description")
    post_type: PostType = Field(..., description="Type: offer or request")
    category_id: Optional[int] = Field(None, description="Category ID")
    
    # Location
    address: Optional[str] = Field(None, description="Address")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    radius_km: float = Field(5.0, ge=0.1, le=50, description="Visibility radius in km")
    
    # Contact info
    contact_phone: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[str] = Field(None, max_length=255)
    
    # Tags
    tags: Optional[str] = Field(None, max_length=255, description="Comma-separated tags")


class PostCreate(PostBase):
    """Schema for creating a post"""
    expires_at: Optional[datetime] = Field(None, description="Expiration date (defaults to 7 days)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Free garden veggies",
                "description": "I have extra tomatoes and cucumbers from my garden. Pickup by 6pm today.",
                "post_type": "offer",
                "category_id": 1,
                "address": "123 Main St, Neighborhood",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "radius_km": 2.0,
                "contact_phone": "+1234567890",
                "tags": "organic,vegetables,garden"
            }
        }


class PostUpdate(BaseModel):
    """Schema for updating a post"""
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)
    post_type: Optional[PostType] = Field(None)
    category_id: Optional[int] = Field(None)
    address: Optional[str] = Field(None)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: Optional[float] = Field(None, ge=0.1, le=50)
    status: Optional[PostStatus] = Field(None)
    contact_phone: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[str] = Field(None, max_length=255)
    tags: Optional[str] = Field(None, max_length=255)
    expires_at: Optional[datetime] = Field(None)


class PostImageResponse(BaseModel):
    """Schema for post image response"""
    id: int
    filename: str
    url: Optional[str]
    mime_type: Optional[str]
    width: Optional[int]
    height: Optional[int]
    order: int
    
    class Config:
        from_attributes = True


class UserSummary(BaseModel):
    """Summary user info for post responses"""
    id: int
    full_name: Optional[str]
    avatar_url: Optional[str]
    reputation_score: int
    
    class Config:
        from_attributes = True


class CategorySummary(BaseModel):
    """Summary category info for post responses"""
    id: int
    name: str
    color: str
    icon: Optional[str]
    
    class Config:
        from_attributes = True


class PostResponse(BaseModel):
    """Schema for post response"""
    id: int
    title: str
    description: Optional[str]
    post_type: PostType
    status: PostStatus
    
    # Category
    category: Optional[CategorySummary]
    category_id: Optional[int]
    
    # Location
    address: Optional[str]
    latitude: float
    longitude: float
    radius_km: float
    
    # User
    user: UserSummary
    user_id: int
    
    # Images
    images: List[PostImageResponse] = []
    
    # Contact
    contact_phone: Optional[str]
    contact_email: Optional[str]
    
    # Tags
    tags: Optional[str]
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime]
    expires_at: datetime
    
    # Stats
    view_count: int
    
    # Computed
    is_offer: bool
    is_request: bool
    is_expired: bool
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "Free garden veggies",
                "description": "Extra tomatoes and cucumbers",
                "post_type": "offer",
                "status": "active",
                "category": {"id": 1, "name": "Food", "color": "#10b981", "icon": "utensils"},
                "address": "123 Main St",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "radius_km": 2.0,
                "user": {"id": 1, "full_name": "John Doe", "reputation_score": 5},
                "images": [],
                "contact_phone": "+1234567890",
                "tags": "organic,vegetables",
                "created_at": "2024-01-01T00:00:00Z",
                "expires_at": "2024-01-08T00:00:00Z",
                "view_count": 10,
                "is_offer": True,
                "is_request": False,
                "is_expired": False
            }
        }


class PostListResponse(BaseModel):
    """Schema for listing posts"""
    id: int
    title: str
    post_type: PostType
    status: PostStatus
    latitude: float
    longitude: float
    category: Optional[CategorySummary]
    user: UserSummary
    created_at: datetime
    expires_at: datetime
    view_count: int
    is_offer: bool
    is_request: bool
    is_expired: bool
    
    class Config:
        from_attributes = True


class PostFilterParams(BaseModel):
    """Schema for post filter parameters"""
    post_type: Optional[PostType] = Field(None, description="Filter by type (offer/request)")
    category_id: Optional[int] = Field(None, description="Filter by category")
    radius_km: Optional[float] = Field(None, ge=0.1, le=50, description="Search radius in km")
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    min_latitude: Optional[float] = Field(None)
    max_latitude: Optional[float] = Field(None)
    min_longitude: Optional[float] = Field(None)
    max_longitude: Optional[float] = Field(None)
    status: Optional[PostStatus] = Field(None, description="Filter by status")
    user_id: Optional[int] = Field(None, description="Filter by user")
    search: Optional[str] = Field(None, description="Search in title and description")
    tags: Optional[str] = Field(None, description="Filter by tags (comma-separated)")
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
