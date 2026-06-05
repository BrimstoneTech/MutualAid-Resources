"""
Category Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional


class CategoryBase(BaseModel):
    """Base category schema"""
    name: str = Field(..., min_length=1, max_length=50, description="Category name")
    description: Optional[str] = Field(None, max_length=500, description="Description")
    icon: Optional[str] = Field(None, max_length=50, description="Icon name")
    color: Optional[str] = Field("#6366f1", max_length=20, description="Color hex code")


class CategoryCreate(CategoryBase):
    """Schema for creating a category"""
    pass


class CategoryUpdate(CategoryBase):
    """Schema for updating a category"""
    pass


class CategoryResponse(CategoryBase):
    """Schema for category response"""
    id: int
    post_count: int = 0
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Food",
                "description": "Fresh produce, canned goods, meals",
                "icon": "utensils",
                "color": "#10b981",
                "post_count": 42
            }
        }
