from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "WhatsApp CV AI System"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Twilio
    TWILIO_ACCOUNT_SID: str = "test"
    TWILIO_AUTH_TOKEN: str = "test"
    TWILIO_WHATSAPP_NUMBER: str = "test"
    TWILIO_WEBHOOK_SECRET: Optional[str] = None
    
    # Gemini AI
    GEMINI_API_KEY: str = "test"
    
    # Database - Using SQLite for development
    DATABASE_URL: str = "sqlite:///./cv_ai.db"
    
    # Google Sheets
    GOOGLE_SHEETS_CREDENTIALS_FILE: Optional[str] = None
    GOOGLE_SHEET_ID: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    HASH_SALT: str = "your-hash-salt-change-in-production"
    
    class Config:
        env_file = ".env"

_settings_instance = None

def get_settings() -> Settings:
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance