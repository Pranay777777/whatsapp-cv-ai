# test_step4.py
import os
import sys
from datetime import datetime

def test_step4():
    print("=== STEP 4: PYDANTIC SCHEMAS TEST ===")
    
    # Test 1: File structure
    print("1. Testing file structure...")
    required_files = [
        'app/schemas/__init__.py',
        'app/schemas/candidate.py'
    ]
    
    all_files_exist = True
    for file in required_files:
        file_path = file.replace('/', '\\')
        if os.path.exists(file_path):
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file}")
            all_files_exist = False
    
    if not all_files_exist:
        print("❌ Missing schema files!")
        return False
    
    # Test 2: Schema imports
    print("2. Testing schema imports...")
    try:
        from app.schemas.candidate import (
            EducationEntry, CandidateBase, CandidateCreate, 
            CandidateResponse, CandidateSearch, AIExtractionResponse
        )
        print("   ✓ All schemas imported successfully")
    except Exception as e:
        print(f"   ✗ Schema import error: {e}")
        return False
    
    # Test 3: Schema functionality
    print("3. Testing schema functionality...")
    try:
        # Test EducationEntry
        education = EducationEntry(
            degree="Bachelor of Science",
            institution="University of Test",
            year="2020",
            field="Computer Science"
        )
        print("   ✓ EducationEntry schema working")
        
        # Test CandidateBase
        candidate_data = {
            "full_name": "John Doe",
            "email": "john.doe@example.com",
            "skills": ["Python", "FastAPI", "SQL"],
            "experience_years": 5.0,
            "education": [education.dict()]
        }
        
        candidate_base = CandidateBase(**candidate_data)
        print("   ✓ CandidateBase schema working")
        
        # Test CandidateCreate
        candidate_create = CandidateCreate(**candidate_data)
        print("   ✓ CandidateCreate schema working")
        
        # Test CandidateSearch
        search = CandidateSearch(
            query="Python",
            skills=["FastAPI"],
            min_experience=3.0
        )
        print("   ✓ CandidateSearch schema working")
        
        # Test AIExtractionResponse
        ai_response = AIExtractionResponse(
            success=True,
            data=candidate_base,
            confidence=85.5,
            raw_response={"test": "data"}
        )
        print("   ✓ AIExtractionResponse schema working")
        
    except Exception as e:
        print(f"   ✗ Schema functionality error: {e}")
        return False
    
    # Test 4: Data validation
    print("4. Testing data validation...")
    try:
        # Test invalid email
        try:
            invalid_candidate = CandidateBase(
                full_name="Test User",
                email="invalid-email",
                skills=["Python"]
            )
            print("   ✗ Email validation not working")
            return False
        except ValueError:
            print("   ✓ Email validation working")
        
        # Test empty lists handling
        empty_candidate = CandidateBase(
            full_name="Test User",
            skills=None,  # Should be converted to empty list
            education=None  # Should be converted to empty list
        )
        if empty_candidate.skills == [] and empty_candidate.education == []:
            print("   ✓ Empty list validation working")
        else:
            print("   ✗ Empty list validation not working")
            return False
            
    except Exception as e:
        print(f"   ✗ Data validation error: {e}")
        return False
    
    print("\n🎉 STEP 4 COMPLETED SUCCESSFULLY!")
    print("Pydantic schemas are working correctly!")
    print("You can now proceed to Step 5.")
    return True

if __name__ == "__main__":
    success = test_step4()
    if not success:
        print("\n❌ STEP 4 FAILED!")
        print("Please check the errors above.")