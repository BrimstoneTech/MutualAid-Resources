"""
Application settings using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://mutual_aid:mutual_aid_pass@localhost:5432/mutual_aid",
        env="DATABASE_URL"
    )
    
    # Security
    SECRET_KEY: str = Field(
        default="your-secret-key-change-in-production",
        env="SECRET_KEY"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Debug
    DEBUG: bool = Field(
        default=False,
        env="DEBUG"
    )
    
    # Frontend
    FRONTEND_URL: str = Field(
        default="http://localhost:3000",
        env="FRONTEND_URL"
    )
    
    # Uploads
    UPLOAD_DIR: str = Field(
        default="./uploads",
        env="UPLOAD_DIR"
    )
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/webp"]
    
    # Map defaults
    DEFAULT_LAT: float = 0.0
    DEFAULT_LNG: float = 0.0
    DEFAULT_RADIUS_KM: float = 5.0
    
    # Socket.IO
    SOCKET_CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Create settings instance
settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
