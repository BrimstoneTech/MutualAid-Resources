"""
Post model for Mutual Aid & Resource Sharing Map
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime, timezone, timedelta
from enum import Enum
from .database import Base


class PostType(str, Enum):
    OFFER = "offer"
    REQUEST = "request"


class PostStatus(str, Enum):
    ACTIVE = "active"
    CLAIMED = "claimed"
    COMPLETED = "completed"
    EXPIRED = "expired"
    DELETED = "deleted"


class Post(Base):
    """
    Post model for offers and requests
    """
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Type and status
    post_type = Column(String(10), nullable=False, default=PostType.OFFER)
    status = Column(String(20), nullable=False, default=PostStatus.ACTIVE)
    
    # Content
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Category
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    category = relationship("Category", back_populates="posts")
    
    # Location
    address = Column(Text, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=False)
    
    # Radius for visibility (km)
    radius_km = Column(Float, default=5.0)
    
    # Images
    images = relationship("PostImage", back_populates="post", cascade="all, delete-orphan")
    
    # User
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="posts")
    
    # Expiration
    expires_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) + timedelta(days=7))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))
    
    # View count
    view_count = Column(Integer, default=0)
    
    # Contact info (optional, can be overridden per post)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(255), nullable=True)
    
    # Tags for search
    tags = Column(String(255), nullable=True)  # Comma-separated
    
    def __repr__(self):
        return f"<Post(id={self.id}, type={self.post_type}, title={self.title[:20]})>"
    
    @property
    def is_expired(self) -> bool:
        return self.expires_at < datetime.now(timezone.utc)
    
    @property
    def is_offer(self) -> bool:
        return self.post_type == PostType.OFFER
    
    @property
    def is_request(self) -> bool:
        return self.post_type == PostType.REQUEST


class PostImage(Base):
    """
    Post image model for storing multiple images per post
    """
    __tablename__ = "post_images"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    post = relationship("Post", back_populates="images")
    
    # Image file info
    filename = Column(String(255), nullable=False)
    filepath = Column(String(500), nullable=False)
    url = Column(String(500), nullable=True)
    
    # Metadata
    mime_type = Column(String(50), nullable=True)
    size_bytes = Column(Integer, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    
    # Order
    order = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f"<PostImage(id={self.id}, post_id={self.post_id}, filename={self.filename})>"
