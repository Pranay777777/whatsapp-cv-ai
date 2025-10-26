from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.models.candidate import Candidate
from app.models.parsing_log import ParsingLog
from app.schemas.candidate import CandidateCreate, CandidateSearch
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    @staticmethod
    def create_candidate(db: Session, candidate_data: CandidateCreate) -> Candidate:
        """Create a new candidate record"""
        try:
            # Convert Pydantic model to dict for SQLAlchemy
            candidate_dict = candidate_data.model_dump()
            db_candidate = Candidate(**candidate_dict)
            db.add(db_candidate)
            db.commit()
            db.refresh(db_candidate)
            logger.info(f"Created candidate record: {db_candidate.id}")
            return db_candidate
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create candidate: {str(e)}")
            raise

    @staticmethod
    def get_candidate_by_id(db: Session, candidate_id: int) -> Optional[Candidate]:
        """Get candidate by ID"""
        try:
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if candidate:
                logger.debug(f"Retrieved candidate: {candidate_id}")
            else:
                logger.debug(f"Candidate not found: {candidate_id}")
            return candidate
        except Exception as e:
            logger.error(f"Error getting candidate {candidate_id}: {str(e)}")
            return None

    @staticmethod
    def get_all_candidates(db: Session, skip: int = 0, limit: int = 100) -> List[Candidate]:
        """Get all candidates with pagination"""
        try:
            candidates = db.query(Candidate).offset(skip).limit(limit).all()
            logger.debug(f"Retrieved {len(candidates)} candidates")
            return candidates
        except Exception as e:
            logger.error(f"Error getting all candidates: {str(e)}")
            return []

    @staticmethod
    def search_candidates(db: Session, search: CandidateSearch, 
                         page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """Search candidates with filters"""
        try:
            query = db.query(Candidate)
            
            # Text search across multiple fields
            if search.query:
                search_term = f"%{search.query}%"
                query = query.filter(
                    Candidate.full_name.ilike(search_term) |
                    Candidate.skills.ilike(search_term) |
                    Candidate.current_company.ilike(search_term) |
                    Candidate.summary.ilike(search_term)
                )
            
            # Skills filter
            if search.skills:
                for skill in search.skills:
                    query = query.filter(Candidate.skills.ilike(f"%{skill}%"))
            
            # Experience filter
            if search.min_experience is not None:
                query = query.filter(Candidate.experience_years >= search.min_experience)
            if search.max_experience is not None:
                query = query.filter(Candidate.experience_years <= search.max_experience)
            
            # Location filter
            if search.location:
                query = query.filter(Candidate.location.ilike(f"%{search.location}%"))
            
            # Count total results
            total_count = query.count()
            
            # Apply pagination
            candidates = query.offset((page - 1) * page_size).limit(page_size).all()
            
            logger.info(f"Search completed: {len(candidates)} candidates found out of {total_count}")
            
            return {
                "candidates": candidates,
                "total_count": total_count,
                "page": page,
                "page_size": page_size
            }
            
        except Exception as e:
            logger.error(f"Error searching candidates: {str(e)}")
            return {
                "candidates": [],
                "total_count": 0,
                "page": page,
                "page_size": page_size
            }

    @staticmethod
    def update_candidate(db: Session, candidate_id: int, update_data: Dict[str, Any]) -> Optional[Candidate]:
        """Update candidate information"""
        try:
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if not candidate:
                logger.warning(f"Candidate not found for update: {candidate_id}")
                return None
            
            for field, value in update_data.items():
                if hasattr(candidate, field):
                    setattr(candidate, field, value)
            
            db.commit()
            db.refresh(candidate)
            logger.info(f"Updated candidate: {candidate_id}")
            return candidate
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating candidate {candidate_id}: {str(e)}")
            return None

    @staticmethod
    def delete_candidate(db: Session, candidate_id: int) -> bool:
        """Delete candidate by ID"""
        try:
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if candidate:
                db.delete(candidate)
                db.commit()
                logger.info(f"Deleted candidate: {candidate_id}")
                return True
            else:
                logger.warning(f"Candidate not found for deletion: {candidate_id}")
                return False
                
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting candidate {candidate_id}: {str(e)}")
            return False

    @staticmethod
    def create_parsing_log(db: Session, log_data: Dict[str, Any]) -> ParsingLog:
        """Create parsing log entry"""
        try:
            log = ParsingLog(**log_data)
            db.add(log)
            db.commit()
            db.refresh(log)
            logger.info(f"Created parsing log: {log.id}")
            return log
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create parsing log: {str(e)}")
            raise

    @staticmethod
    def candidate_exists(db: Session, email: str) -> bool:
        """Check if candidate with email already exists"""
        try:
            if not email:
                return False
            exists = db.query(Candidate).filter(Candidate.email == email).first() is not None
            if exists:
                logger.info(f"Candidate with email {email} already exists")
            return exists
        except Exception as e:
            logger.error(f"Error checking candidate existence: {str(e)}")
            return False

    @staticmethod
    def get_parsing_logs(db: Session, candidate_id: Optional[int] = None, 
                        limit: int = 50) -> List[ParsingLog]:
        """Get parsing logs, optionally filtered by candidate"""
        try:
            query = db.query(ParsingLog)
            if candidate_id:
                query = query.filter(ParsingLog.candidate_id == candidate_id)
            
            logs = query.order_by(ParsingLog.created_at.desc()).limit(limit).all()
            logger.debug(f"Retrieved {len(logs)} parsing logs")
            return logs
        except Exception as e:
            logger.error(f"Error getting parsing logs: {str(e)}")
            return []

    @staticmethod
    def get_candidates_count(db: Session) -> int:
        """Get total number of candidates"""
        try:
            count = db.query(Candidate).count()
            logger.debug(f"Total candidates count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error getting candidates count: {str(e)}")
            return 0

    @staticmethod
    def get_recent_candidates(db: Session, limit: int = 10) -> List[Candidate]:
        """Get most recently added candidates"""
        try:
            candidates = db.query(Candidate).order_by(Candidate.created_at.desc()).limit(limit).all()
            logger.debug(f"Retrieved {len(candidates)} recent candidates")
            return candidates
        except Exception as e:
            logger.error(f"Error getting recent candidates: {str(e)}")
            return []