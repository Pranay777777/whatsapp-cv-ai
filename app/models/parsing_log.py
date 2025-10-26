from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class ParsingLog(Base):
    __tablename__ = "parsing_logs"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'))
    
    # Input data
    original_text = Column(Text)
    file_name = Column(String(255))
    file_type = Column(String(50))
    
    # Processing info
    ai_model_used = Column(String(100))
    raw_ai_response = Column(Text)
    parsing_confidence = Column(Integer)  # 0-100
    
    # Status
    status = Column(String(50))  # success, partial_success, failed
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())