"""
User Pydantic schemas
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from .common import Location


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, max_length=100, description="Full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")


class UserCreate(UserBase):
    """Schema for creating a user"""
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    address: Optional[str] = Field(None, description="Home address")
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude")
    bio: Optional[str] = Field(None, max_length=500, description="Bio")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123",
                "full_name": "John Doe",
                "phone": "+1234567890",
                "address": "123 Main St, City",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "bio": "I love sharing resources with my community!"
            }
        }


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    full_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    bio: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = Field(None, max_length=500)


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="Password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    email: EmailStr
    full_name: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    bio: Optional[str]
    avatar_url: Optional[str]
    reputation_score: int
    is_verified: bool
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "full_name": "John Doe",
                "phone": "+1234567890",
                "address": "123 Main St, City",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "bio": "I love sharing resources!",
                "reputation_score": 5,
                "is_verified": True,
                "is_active": True,
                "is_admin": False,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }


class UserMe(UserResponse):
    """Schema for current user (includes sensitive info)"""
    pass


class UserListResponse(BaseModel):
    """Schema for listing users"""
    id: int
    email: EmailStr
    full_name: Optional[str]
    avatar_url: Optional[str]
    reputation_score: int
    is_verified: bool
    latitude: Optional[float]
    longitude: Optional[float]
    
    class Config:
        from_attributes = True
