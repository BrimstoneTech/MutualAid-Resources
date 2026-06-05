"""
Category model for Mutual Aid & Resource Sharing Map
"""
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from .database import Base


class Category(Base):
    """
    Category model for post categorization
    """
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(50), nullable=True)  # Icon name for frontend
    color = Column(String(20), nullable=True, default="#6366f1")  # Default indigo
    
    # Relationships
    posts = relationship("Post", back_populates="category")
    
    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"


# Default categories
DEFAULT_CATEGORIES = [
    {"name": "Food", "description": "Fresh produce, canned goods, meals", "icon": "utensils", "color": "#10b981"},
    {"name": "Tools", "description": "Ladders, drills, gardening tools", "icon": "wrench", "color": "#f59e0b"},
    {"name": "Skills", "description": "Tutoring, repairs, lessons", "icon": "brain", "color": "#8b5cf6"},
    {"name": "Rides", "description": "Transportation, carpooling", "icon": "car", "color": "#ef4444"},
    {"name": "Clothing", "description": "Clothes, shoes, accessories", "icon": "tshirt", "color": "#ec4899"},
    {"name": "Books", "description": "Books, magazines, educational materials", "icon": "book", "color": "#3b82f6"},
    {"name": "Electronics", "description": "Gadgets, appliances, tech", "icon": "laptop", "color": "#06b6d4"},
    {"name": "Furniture", "description": "Chairs, tables, beds", "icon": "chair", "color": "#84cc16"},
    {"name": "Toys", "description": "Children's toys, games", "icon": "gamepad", "color": "#f97316"},
    {"name": "Other", "description": "Miscellaneous items", "icon": "box", "color": "#6b7280"},
]
