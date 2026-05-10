"""
Configuration module for SecureShare backend
"""
import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings from environment variables
    """
    # Security
    SECRET_KEY: str = "your-secret-key-here-min-32-chars-long-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Server
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]
    
    # File handling
    UPLOAD_DIRECTORY: str = "./uploads"
    MAX_FILE_SIZE: int = 104857600  # 100MB
    
    # Room settings
    ROOM_TIMEOUT_SECONDS: int = 3600  # 1 hour
    ROOM_CLEANUP_INTERVAL: int = 300  # 5 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
