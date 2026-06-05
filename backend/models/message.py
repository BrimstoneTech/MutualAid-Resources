"""
Message and Conversation models for Mutual Aid & Resource Sharing Map
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base


class Conversation(Base):
    """
    Conversation model for messaging between users
    """
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Participants
    user1_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user2_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user1 = relationship("User", foreign_keys=[user1_id], back_populates="sent_conversations")
    user2 = relationship("User", foreign_keys=[user2_id], back_populates="received_conversations")
    
    # Post reference (if conversation started from a post)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=True)
    post = relationship("Post")
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))
    
    # Messages
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")
    
    # Last message info (denormalized for performance)
    last_message_id = Column(Integer, nullable=True)
    last_message_content = Column(Text, nullable=True)
    last_message_at = Column(DateTime(timezone=True), nullable=True)
    last_message_by_id = Column(Integer, nullable=True)
    
    # Unread counts
    user1_unread = Column(Integer, default=0)
    user2_unread = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, user1={self.user1_id}, user2={self.user2_id})>"
    
    @property
    def other_user(self, current_user_id: int):
        """Get the other user in the conversation"""
        return self.user2 if current_user_id == self.user1_id else self.user1
    
    @property
    def unread_count(self, current_user_id: int) -> int:
        """Get unread count for current user"""
        if current_user_id == self.user1_id:
            return self.user1_unread
        return self.user2_unread


class Message(Base):
    """
    Message model for individual messages in a conversation
    """
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Conversation
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    conversation = relationship("Conversation", back_populates="messages")
    
    # Sender and recipient
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    recipient = relationship("User", foreign_keys=[recipient_id], back_populates="received_messages")
    
    # Content
    content = Column(Text, nullable=False)
    
    # Status
    is_read = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f"<Message(id={self.id}, sender={self.sender_id}, conversation={self.conversation_id})>"
