from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Float, Boolean
from sqlalchemy.sql import func
from app.core.database import Base
import hashlib

def hash_sensitive_data(data: str) -> str:
    """Hash sensitive data for privacy"""
    if not data:
        return ""
    # Use a simple salt for development
    salt = "dev-salt-change-in-production"
    return hashlib.sha256(f"{data}{salt}".encode()).hexdigest()

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    
    # Hashed identifiers for privacy
    email_hash = Column(String(64), index=True)
    phone_hash = Column(String(64), index=True)
    name_hash = Column(String(64), index=True)
    
    # Parsed data
    full_name = Column(String(255))
    email = Column(String(255))
    phone_number = Column(String(50))
    skills = Column(JSON)  # List of skills
    experience_years = Column(Float)
    education = Column(JSON)  # List of education entries
    current_company = Column(String(255))
    current_position = Column(String(255))
    location = Column(String(255))
    summary = Column(Text)
    
    # Source information
    source_type = Column(String(50), default="whatsapp")
    original_filename = Column(String(255))
    file_type = Column(String(50))
    
    # Processing metadata
    parsing_confidence = Column(Float)
    ai_model_used = Column(String(100))
    requires_manual_review = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __init__(self, **kwargs):
        # Hash sensitive fields before storage
        if 'email' in kwargs and kwargs['email']:
            kwargs['email_hash'] = hash_sensitive_data(kwargs['email'])
        if 'phone_number' in kwargs and kwargs['phone_number']:
            kwargs['phone_hash'] = hash_sensitive_data(kwargs['phone_number'])
        if 'full_name' in kwargs and kwargs['full_name']:
            kwargs['name_hash'] = hash_sensitive_data(kwargs['full_name'])
        super().__init__(**kwargs)