"""
File upload utilities
"""
import os
import uuid
import imghdr
from pathlib import Path
from typing import Optional, Tuple, BinaryIO
from PIL import Image
from config.settings import settings


async def save_upload_file(
    file: BinaryIO,
    filename: str,
    mime_type: str,
    size_bytes: int
) -> Tuple[str, str, dict]:
    """
    Save an uploaded file and return the saved filename and path.
    Returns (filename, filepath, metadata)
    """
    # Validate file type
    if mime_type not in settings.ALLOWED_IMAGE_TYPES:
        raise ValueError(f"File type {mime_type} not allowed. Allowed: {settings.ALLOWED_IMAGE_TYPES}")
    
    # Validate file size
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if size_bytes > max_size:
        raise ValueError(f"File too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB")
    
    # Generate unique filename
    ext = Path(filename).suffix.lower()
    if ext not in ['.jpg', '.jpeg', '.png', '.webp']:
        # Try to detect actual image type
        file.seek(0)
        detected_type = imghdr.what(file)
        if detected_type:
            ext = f".{detected_type}"
        else:
            ext = ".jpg"
    
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Ensure directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Save file
    file.seek(0)
    with open(filepath, 'wb') as f:
        f.write(file.read())
    
    # Get image dimensions
    width, height = None, None
    try:
        with Image.open(filepath) as img:
            width, height = img.size
    except Exception:
        pass
    
    # Build metadata
    metadata = {
        "filename": unique_filename,
        "filepath": filepath,
        "mime_type": mime_type,
        "size_bytes": size_bytes,
        "width": width,
        "height": height,
        "url": f"/uploads/{unique_filename}"
    }
    
    return unique_filename, filepath, metadata


async def delete_file(filepath: str) -> bool:
    """
    Delete a file from the filesystem.
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
    except Exception:
        return False


def get_file_url(filename: str) -> str:
    """
    Get the URL for a file.
    """
    return f"/uploads/{filename}"


def get_file_path(filename: str) -> str:
    """
    Get the full filesystem path for a file.
    """
    return os.path.join(settings.UPLOAD_DIR, filename)


def validate_image_file(file: BinaryIO, mime_type: str) -> bool:
    """
    Validate that a file is a valid image.
    """
    if mime_type not in settings.ALLOWED_IMAGE_TYPES:
        return False
    
    try:
        file.seek(0)
        img = Image.open(file)
        img.verify()
        file.seek(0)
        return True
    except Exception:
        return False
