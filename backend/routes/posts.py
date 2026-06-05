"""
Post endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.orm import joinedload, selectinload
from geoalchemy2 import functions as geo_funcs
from typing import Optional, List, Dict, Any
import os
from datetime import datetime, timezone, timedelta

from models.database import get_db
from models.post import Post, PostImage, PostType, PostStatus
from models.user import User
from models.category import Category
from schemas.post import (
    PostCreate,
    PostUpdate,
    PostResponse,
    PostListResponse,
    PostFilterParams,
)
from schemas.common import PaginatedResponse
from routes.auth import get_current_user, get_optional_current_user
from utils.file import save_upload_file, delete_file, get_file_url
from utils.geo import calculate_distance_km, create_point
from config.settings import settings

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Create a new post."""
    # Create post
    expires_at = post_data.expires_at or (datetime.now(timezone.utc) + timedelta(days=7))
    
    new_post = Post(
        title=post_data.title,
        description=post_data.description,
        post_type=post_data.post_type,
        category_id=post_data.category_id,
        address=post_data.address,
        latitude=post_data.latitude,
        longitude=post_data.longitude,
        radius_km=post_data.radius_km,
        contact_phone=post_data.contact_phone,
        contact_email=post_data.contact_email,
        tags=post_data.tags,
        user_id=current_user.id,
        expires_at=expires_at,
        location=create_point(post_data.latitude, post_data.longitude),
    )
    
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    
    return PostResponse.model_validate(new_post)


@router.get("/", response_model=PaginatedResponse)
async def list_posts(
    latitude: Optional[float] = Query(None, ge=-90, le=90),
    longitude: Optional[float] = Query(None, ge=-180, le=180),
    radius_km: Optional[float] = Query(5.0, ge=0.1, le=50),
    post_type: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> PaginatedResponse:
    """List posts with filtering and pagination."""
    # Build query
    query = select(Post)
    
    # Join for eager loading
    query = query.options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    # Filter by type
    if post_type:
        query = query.where(Post.post_type == post_type)
    
    # Filter by category
    if category_id:
        query = query.where(Post.category_id == category_id)
    
    # Filter by status
    if status:
        query = query.where(Post.status == status)
    
    # Filter by user
    if user_id:
        query = query.where(Post.user_id == user_id)
    
    # Filter by search
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                Post.title.ilike(search_pattern),
                Post.description.ilike(search_pattern),
                Post.address.ilike(search_pattern),
                Post.tags.ilike(search_pattern),
            )
        )
    
    # Filter by tags
    if tags:
        tag_patterns = [f"%{tag.strip()}%" for tag in tags.split(",")]
        tag_conditions = [Post.tags.ilike(pattern) for pattern in tag_patterns]
        query = query.where(or_(*tag_conditions))
    
    # Spatial filter (if location provided)
    if latitude and longitude:
        # Use PostGIS for spatial queries
        point = create_point(latitude, longitude)
        
        # Calculate distance in meters and filter
        # ST_DWithin requires geography type for meter-based distance
        query = query.where(
            geo_funcs.ST_DWithin(
                geo_funcs.ST_Geography(Post.location),
                geo_funcs.ST_Geography(point),
                radius_km * 1000  # Convert km to meters
            )
        )
    
    # Only show active, non-deleted posts
    query = query.where(
        Post.status != PostStatus.DELETED,
        or_(
            Post.expires_at > datetime.now(timezone.utc),
            Post.status == PostStatus.COMPLETED
        )
    )
    
    # Order by most recent
    query = query.order_by(Post.created_at.desc())
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    posts = result.scalars().all()
    
    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size
    
    # Convert to response
    items = [PostListResponse.model_validate(p) for p in posts]
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/nearby", response_model=List[PostListResponse])
async def get_nearby_posts(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(5.0, ge=0.1, le=50),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[PostListResponse]:
    """Get posts within a radius of a location."""
    point = create_point(latitude, longitude)
    
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    # Spatial query
    query = query.where(
        geo_funcs.ST_DWithin(
            geo_funcs.ST_Geography(Post.location),
            geo_funcs.ST_Geography(point),
            radius_km * 1000
        ),
        Post.status != PostStatus.DELETED,
        Post.expires_at > datetime.now(timezone.utc)
    )
    
    query = query.order_by(Post.created_at.desc())
    query = query.limit(limit)
    
    result = await db.execute(query)
    posts = result.scalars().all()
    
    return [PostListResponse.model_validate(p) for p in posts]


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> PostResponse:
    """Get a single post by ID."""
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    result = await db.execute(
        query.where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Increment view count
    post.view_count += 1
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Update a post."""
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    result = await db.execute(
        query.where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Check ownership or admin
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post"
        )
    
    # Update fields
    for field, value in post_data.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    
    # Update location geometry if coordinates provided
    if post_data.latitude and post_data.longitude:
        post.location = create_point(post_data.latitude, post_data.longitude)
        post.latitude = post_data.latitude
        post.longitude = post_data.longitude
    
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.delete("/{post_id}", response_model=PostResponse)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Delete a post (soft delete)."""
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    result = await db.execute(
        query.where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Check ownership or admin
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post"
        )
    
    # Soft delete
    post.status = PostStatus.DELETED
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.post("/{post_id}/images", response_model=PostResponse)
async def upload_post_images(
    post_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Upload images for a post."""
    result = await db.execute(
        select(Post).options(
            joinedload(Post.user),
            joinedload(Post.category),
            joinedload(Post.images)
        ).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Check ownership
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to upload images for this post"
        )
    
    # Process each file
    for i, file in enumerate(files):
        # Validate file type
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {file.filename} type not allowed"
            )
        
        # Validate file size
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        
        max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if file_size > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {file.filename} too large"
            )
        
        # Save file
        try:
            filename, filepath, metadata = await save_upload_file(
                file.file,
                file.filename,
                file.content_type,
                file_size
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        
        # Create post image
        post_image = PostImage(
            post_id=post.id,
            filename=filename,
            filepath=filepath,
            url=get_file_url(filename),
            mime_type=file.content_type,
            size_bytes=file_size,
            width=metadata.get("width"),
            height=metadata.get("height"),
            order=i
        )
        
        db.add(post_image)
    
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.delete("/{post_id}/images/{image_id}", response_model=PostResponse)
async def delete_post_image(
    post_id: int,
    image_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Delete an image from a post."""
    result = await db.execute(
        select(PostImage).where(PostImage.id == image_id, PostImage.post_id == post_id)
    )
    post_image = result.scalar_one_or_none()
    
    if post_image is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )
    
    # Check ownership
    result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this image"
        )
    
    # Delete file from filesystem
    await delete_file(post_image.filepath)
    
    # Delete from database
    await db.delete(post_image)
    await db.commit()
    
    # Refresh post
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.post("/{post_id}/claim", response_model=PostResponse)
async def claim_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Claim a post (mark as claimed)."""
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    result = await db.execute(
        query.where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Only requests can be claimed
    if post.post_type != PostType.REQUEST:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only requests can be claimed"
        )
    
    # Check if already claimed
    if post.status == PostStatus.CLAIMED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Post already claimed"
        )
    
    # Check if expired
    if post.is_expired:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Post has expired"
        )
    
    # Claim the post
    post.status = PostStatus.CLAIMED
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)


@router.post("/{post_id}/complete", response_model=PostResponse)
async def complete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PostResponse:
    """Mark a post as completed."""
    query = select(Post).options(
        joinedload(Post.user),
        joinedload(Post.category),
        joinedload(Post.images)
    )
    
    result = await db.execute(
        query.where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Check ownership
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to complete this post"
        )
    
    # Mark as completed
    post.status = PostStatus.COMPLETED
    await db.commit()
    await db.refresh(post)
    
    return PostResponse.model_validate(post)
