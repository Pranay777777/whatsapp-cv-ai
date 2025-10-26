from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class EducationEntry(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[str] = None
    field: Optional[str] = None

    class Config:
        from_attributes = True

class CandidateBase(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    skills: List[str] = []
    experience_years: Optional[float] = None
    education: List[EducationEntry] = []
    current_company: Optional[str] = None
    current_position: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None

    @validator('skills', pre=True)
    def validate_skills(cls, v):
        if v is None:
            return []
        return v

    @validator('education', pre=True)
    def validate_education(cls, v):
        if v is None:
            return []
        return v

class CandidateCreate(CandidateBase):
    source_type: str = "whatsapp"
    original_filename: Optional[str] = None
    file_type: Optional[str] = None
    parsing_confidence: Optional[float] = None
    ai_model_used: Optional[str] = None

class CandidateResponse(CandidateBase):
    id: int
    source_type: str
    parsing_confidence: Optional[float]
    requires_manual_review: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class CandidateSearch(BaseModel):
    query: Optional[str] = None
    skills: Optional[List[str]] = None
    min_experience: Optional[float] = None
    max_experience: Optional[float] = None
    location: Optional[str] = None

class CandidateListResponse(BaseModel):
    candidates: List[CandidateResponse]
    total_count: int
    page: int
    page_size: int

class AIExtractionResponse(BaseModel):
    success: bool
    data: Optional[CandidateBase] = None
    confidence: float
    raw_response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class WebhookResponse(BaseModel):
    success: bool
    message: str
    candidate_id: Optional[int] = None
    error: Optional[str] = None