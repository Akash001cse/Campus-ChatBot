from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    MONGODB_URI: str = "mongodb://localhost:27017/"
    DATABASE_NAME: str = "adhi_college_db"
    
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production-min-32-chars-long"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    
    UPLOAD_DIR: str = "uploads"
    NOTES_DIR: str = "uploads/notes"
    TIMETABLES_DIR: str = "uploads/timetables"
    
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
