"""
Message endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import joinedload
from typing import Optional, List
from datetime import datetime, timezone

from models.database import get_db
from models.message import Message, Conversation
from models.post import Post
from models.user import User
from schemas.message import (
    MessageCreate,
    MessageResponse,
    ConversationResponse,
    ConversationListResponse,
    ConversationDetailResponse,
)
from routes.auth import get_current_user

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ConversationResponse:
    """Create a new conversation or add to existing one."""
    recipient = await db.get(User, message_data.recipient_id)
    
    if recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found"
        )
    
    # Check if conversation already exists
    query = select(Conversation).where(
        or_(
            and_(Conversation.user1_id == current_user.id, Conversation.user2_id == recipient.id),
            and_(Conversation.user1_id == recipient.id, Conversation.user2_id == current_user.id)
        )
    )
    
    result = await db.execute(query)
    conversation = result.scalar_one_or_none()
    
    if conversation is None:
        # Create new conversation
        conversation = Conversation(
            user1_id=current_user.id,
            user2_id=recipient.id,
            post_id=message_data.post_id,
            is_active=True
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
    
    # Create message
    message = Message(
        conversation_id=conversation.id,
        sender_id=current_user.id,
        recipient_id=recipient.id,
        content=message_data.content
    )
    
    db.add(message)
    await db.commit()
    await db.refresh(message)
    
    # Update conversation last message info
    conversation.last_message_id = message.id
    conversation.last_message_content = message.content
    conversation.last_message_at = message.created_at
    conversation.last_message_by_id = current_user.id
    
    # Update unread count for recipient
    if conversation.user1_id == recipient.id:
        conversation.user1_unread += 1
    else:
        conversation.user2_unread += 1
    
    await db.commit()
    await db.refresh(conversation)
    
    return ConversationResponse.model_validate(conversation)


@router.get("/conversations", response_model=List[ConversationListResponse])
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[ConversationListResponse]:
    """List conversations for current user."""
    query = select(Conversation).options(
        joinedload(Conversation.user1),
        joinedload(Conversation.user2),
        joinedload(Conversation.post)
    ).where(
        or_(
            Conversation.user1_id == current_user.id,
            Conversation.user2_id == current_user.id
        )
    ).order_by(Conversation.last_message_at.desc())
    
    result = await db.execute(query)
    conversations = result.scalars().all()
    
    response = []
    for conv in conversations:
        other_user = conv.user2 if conv.user1_id == current_user.id else conv.user1
        
        response.append(ConversationListResponse(
            id=conv.id,
            other_user=other_user,
            last_message_content=conv.last_message_content,
            last_message_at=conv.last_message_at,
            unread_count=conv.unread_count(current_user.id),
            post_id=conv.post_id
        ))
    
    return response


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ConversationDetailResponse:
    """Get conversation with messages."""
    query = select(Conversation).options(
        joinedload(Conversation.user1),
        joinedload(Conversation.user2),
        joinedload(Conversation.post),
        joinedload(Conversation.messages).options(
            joinedload(Message.sender),
            joinedload(Message.recipient)
        )
    ).where(Conversation.id == conversation_id)
    
    result = await db.execute(query)
    conversation = result.scalar_one_or_none()
    
    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Check if user is part of conversation
    if conversation.user1_id != current_user.id and conversation.user2_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this conversation"
        )
    
    # Mark messages as read
    for message in conversation.messages:
        if message.recipient_id == current_user.id and not message.is_read:
            message.is_read = True
    
    # Reset unread count
    if conversation.user1_id == current_user.id:
        conversation.user1_unread = 0
    else:
        conversation.user2_unread = 0
    
    await db.commit()
    await db.refresh(conversation)
    
    return ConversationDetailResponse(
        conversation=ConversationResponse.model_validate(conversation),
        messages=[MessageResponse.model_validate(m) for m in conversation.messages]
    )


@router.post("/conversations/{conversation_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    conversation_id: int,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Send a message in a conversation."""
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    
    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Check if user is part of conversation
    if conversation.user1_id != current_user.id and conversation.user2_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to send message in this conversation"
        )
    
    # Get recipient
    recipient_id = conversation.user2_id if conversation.user1_id == current_user.id else conversation.user1_id
    
    # Create message
    message = Message(
        conversation_id=conversation_id,
        sender_id=current_user.id,
        recipient_id=recipient_id,
        content=message_data.content
    )
    
    db.add(message)
    await db.commit()
    await db.refresh(message)
    
    # Update conversation
    conversation.last_message_id = message.id
    conversation.last_message_content = message.content
    conversation.last_message_at = message.created_at
    conversation.last_message_by_id = current_user.id
    
    # Update unread count for recipient
    if conversation.user1_id == recipient_id:
        conversation.user1_unread += 1
    else:
        conversation.user2_unread += 1
    
    await db.commit()
    await db.refresh(conversation)
    
    return MessageResponse.model_validate(message)


@router.get("/", response_model=List[MessageResponse])
async def list_messages(
    conversation_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[MessageResponse]:
    """List messages for current user."""
    query = select(Message).options(
        joinedload(Message.sender),
        joinedload(Message.recipient),
        joinedload(Message.conversation)
    ).where(
        or_(
            Message.sender_id == current_user.id,
            Message.recipient_id == current_user.id
        )
    )
    
    if conversation_id:
        query = query.where(Message.conversation_id == conversation_id)
    
    query = query.order_by(Message.created_at.desc())
    
    result = await db.execute(query)
    messages = result.scalars().all()
    
    return [MessageResponse.model_validate(m) for m in messages]


@router.put("/{message_id}/read", response_model=MessageResponse)
async def mark_message_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Mark a message as read."""
    result = await db.execute(
        select(Message).options(
            joinedload(Message.sender),
            joinedload(Message.recipient)
        ).where(Message.id == message_id)
    )
    message = result.scalar_one_or_none()
    
    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Check if user is recipient
    if message.recipient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to mark this message as read"
        )
    
    message.is_read = True
    await db.commit()
    await db.refresh(message)
    
    return MessageResponse.model_validate(message)


@router.get("/unread/count", response_model=Dict[str, int])
async def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, int]:
    """Get unread message count for current user."""
    # Count unread messages
    result = await db.execute(
        select(func.count())
        .where(
            Message.recipient_id == current_user.id,
            Message.is_read == False
        )
    )
    unread_count = result.scalar() or 0
    
    return {"unread_count": unread_count}
