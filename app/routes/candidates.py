from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.services.database_service import DatabaseService
from app.schemas.candidate import (
    CandidateResponse, CandidateCreate, CandidateSearch,
    CandidateListResponse, WebhookResponse
)

router = APIRouter()

@router.get("/", response_model=CandidateListResponse)
async def get_candidates(
    skip: int = Query(0, description="Number of records to skip"),
    limit: int = Query(100, description="Number of records to return"),
    db: Session = Depends(get_db)
):
    """Get all candidates with pagination"""
    candidates = DatabaseService.get_all_candidates(db, skip=skip, limit=limit)
    total_count = DatabaseService.get_candidates_count(db)
    
    return CandidateListResponse(
        candidates=candidates,
        total_count=total_count,
        page=(skip // limit) + 1 if limit > 0 else 1,
        page_size=limit
    )

@router.get("/search", response_model=CandidateListResponse)
async def search_candidates(
    query: Optional[str] = Query(None, description="Search term"),
    skills: Optional[List[str]] = Query(None, description="Skills to filter by"),
    min_experience: Optional[float] = Query(None, description="Minimum years of experience"),
    max_experience: Optional[float] = Query(None, description="Maximum years of experience"),
    location: Optional[str] = Query(None, description="Location to filter by"),
    page: int = Query(1, description="Page number"),
    page_size: int = Query(20, description="Number of results per page"),
    db: Session = Depends(get_db)
):
    """Search candidates with filters"""
    search_params = CandidateSearch(
        query=query,
        skills=skills,
        min_experience=min_experience,
        max_experience=max_experience,
        location=location
    )
    
    result = DatabaseService.search_candidates(
        db, search_params, page=page, page_size=page_size
    )
    
    return CandidateListResponse(
        candidates=result["candidates"],
        total_count=result["total_count"],
        page=page,
        page_size=page_size
    )

@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """Get candidate by ID"""
    candidate = DatabaseService.get_candidate_by_id(db, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate

@router.post("/", response_model=CandidateResponse)
async def create_candidate(
    candidate: CandidateCreate,
    db: Session = Depends(get_db)
):
    """Create a new candidate"""
    # Check if candidate already exists
    if DatabaseService.candidate_exists(db, candidate.email):
        raise HTTPException(status_code=400, detail="Candidate with this email already exists")
    
    created_candidate = DatabaseService.create_candidate(db, candidate)
    return created_candidate

@router.put("/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
    candidate_id: int,
    candidate_update: CandidateCreate,
    db: Session = Depends(get_db)
):
    """Update candidate information"""
    # Convert Pydantic model to dict for update
    update_data = candidate_update.model_dump(exclude_unset=True)
    
    updated_candidate = DatabaseService.update_candidate(db, candidate_id, update_data)
    if not updated_candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return updated_candidate

@router.delete("/{candidate_id}", response_model=WebhookResponse)
async def delete_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """Delete candidate by ID"""
    success = DatabaseService.delete_candidate(db, candidate_id)
    if not success:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return WebhookResponse(
        success=True,
        message=f"Candidate {candidate_id} deleted successfully"
    )

@router.get("/stats/count")
async def get_candidates_count(db: Session = Depends(get_db)):
    """Get total number of candidates"""
    count = DatabaseService.get_candidates_count(db)
    return {"total_candidates": count}

@router.get("/recent/", response_model=List[CandidateResponse])
async def get_recent_candidates(
    limit: int = Query(10, description="Number of recent candidates to return"),
    db: Session = Depends(get_db)
):
    """Get most recently added candidates"""
    candidates = DatabaseService.get_recent_candidates(db, limit=limit)
    return candidates