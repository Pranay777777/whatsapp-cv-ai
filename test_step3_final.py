# test_step3_final.py
import os
import sys

def test_step3():
    print("=== STEP 3 FINAL TEST ===")
    
    # Test 1: File structure
    print("1. Testing file structure...")
    required_files = [
        'app/core/__init__.py',
        'app/core/database.py',
        'app/models/__init__.py', 
        'app/models/candidate.py',
        'app/models/parsing_log.py'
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
        print("❌ Missing files!")
        return False
    
    # Test 2: Basic imports
    print("2. Testing basic imports...")
    try:
        from app.core.database import Base, engine, SessionLocal, init_db
        print("   ✓ Database core imports")
        
        from app.models.candidate import Candidate, hash_sensitive_data
        from app.models.parsing_log import ParsingLog
        print("   ✓ Model imports")
        
    except Exception as e:
        print(f"   ✗ Import error: {e}")
        return False
    
    # Test 3: Hashing function
    print("3. Testing hashing function...")
    try:
        test_hash = hash_sensitive_data("test@example.com")
        if test_hash and len(test_hash) == 64:
            print("   ✓ Hashing function working")
        else:
            print("   ✗ Hashing function not working properly")
            return False
    except Exception as e:
        print(f"   ✗ Hashing error: {e}")
        return False
    
    # Test 4: Database initialization
    print("4. Testing database initialization...")
    try:
        init_db()
        print("   ✓ Database initialization successful")
        
        # Check if database file was created
        if os.path.exists("cv_ai.db"):
            print("   ✓ Database file created")
        else:
            print("   ⚠ Database file not created (might be in-memory)")
            
    except Exception as e:
        print(f"   ✗ Database initialization failed: {e}")
        return False
    
    # Test 5: Model functionality
    print("5. Testing model functionality...")
    try:
        # Test creating a candidate instance
        candidate_data = {
            "full_name": "Test User",
            "email": "test@example.com",
            "skills": ["Python", "Testing"],
            "experience_years": 2.5
        }
        
        candidate = Candidate(**candidate_data)
        
        # Check that hashes are created
        if candidate.email_hash and candidate.name_hash:
            print("   ✓ Candidate model with hashing working")
        else:
            print("   ✗ Candidate model hashing not working")
            return False
            
    except Exception as e:
        print(f"   ✗ Model functionality test failed: {e}")
        return False
    
    print("\n🎉 STEP 3 COMPLETED SUCCESSFULLY!")
    print("Database models and setup are working correctly!")
    print("You can now proceed to Step 4.")
    return True

if __name__ == "__main__":
    success = test_step3()
    if not success:
        print("\n❌ STEP 3 FAILED!")
        print("Please check the errors above.")