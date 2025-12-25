"""
Configuration settings for the application.
Created by UOIONHHC
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file in backend folder
load_dotenv()

class Settings:
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    EXA_API_KEY: Optional[str] = os.getenv("EXA_API_KEY")
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://legal_user:legal_pass@localhost:5432/legal_templates"
    )
    
    # Application
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    
    # File Upload
    MAX_UPLOAD_SIZE: int = int(os.getenv("MAX_UPLOAD_SIZE", "10485760"))  # 10MB
    ALLOWED_EXTENSIONS: list = os.getenv("ALLOWED_EXTENSIONS", "docx,pdf").split(",")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # CORS - Ensure localhost:5173 is always included
    _cors_origins_str = os.getenv("CORS_ORIGINS", "")
    if _cors_origins_str:
        # If CORS_ORIGINS is set in env, use it but ensure 5173 is included
        _cors_origins_list = [origin.strip() for origin in _cors_origins_str.split(",") if origin.strip()]
        if "http://localhost:5173" not in _cors_origins_list:
            _cors_origins_list.append("http://localhost:5173")
        CORS_ORIGINS: list = _cors_origins_list
    else:
        # Default origins
        CORS_ORIGINS: list = [
            "http://localhost:5173",
            "http://localhost:7000", 
            "http://localhost:3000",
            "http://localhost:3001"
        ]

settings = Settings()

