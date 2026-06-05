"""
Message and Conversation Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .user import UserListResponse


class MessageCreate(BaseModel):
    """Schema for creating a message"""
    recipient_id: int = Field(..., description="Recipient user ID")
    content: str = Field(..., min_length=1, max_length=2000, description="Message content")
    post_id: Optional[int] = Field(None, description="Post ID if message is about a post")
    
    class Config:
        json_schema_extra = {
            "example": {
                "recipient_id": 2,
                "content": "Hi, I'm interested in your offer!",
                "post_id": 1
            }
        }


class MessageResponse(BaseModel):
    """Schema for message response"""
    id: int
    conversation_id: int
    content: str
    is_read: bool
    is_edited: bool
    is_deleted: bool
    sender: UserListResponse
    recipient: UserListResponse
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    """Schema for conversation response"""
    id: int
    post_id: Optional[int]
    post_title: Optional[str]
    other_user: UserListResponse
    last_message: Optional[MessageResponse]
    last_message_content: Optional[str]
    last_message_at: Optional[datetime]
    last_message_by_id: Optional[int]
    unread_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ConversationListResponse(BaseModel):
    """Schema for listing conversations"""
    id: int
    other_user: UserListResponse
    last_message_content: Optional[str]
    last_message_at: Optional[datetime]
    unread_count: int
    post_id: Optional[int]
    
    class Config:
        from_attributes = True


class ConversationDetailResponse(BaseModel):
    """Schema for conversation detail with messages"""
    conversation: ConversationResponse
    messages: List[MessageResponse]
    
    class Config:
        from_attributes = True
