# test_step3.py
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def test_database_models():
    print("Testing database models and setup...")
    
    # Test that we can import all database components
    try:
        from app.core.database import Base, engine, SessionLocal, init_db
        print("✓ Database core components imported successfully")
        
        from app.models.candidate import Candidate, hash_sensitive_data
        from app.models.parsing_log import ParsingLog
        print("✓ Database models imported successfully")
        
        # Test hashing function
        test_hash = hash_sensitive_data("test@example.com")
        if test_hash and len(test_hash) == 64:  # SHA-256 produces 64 char hex
            print("✓ Data hashing function working correctly")
        else:
            print("✗ Data hashing function not working properly")
            return False
            
        return True
        
    except Exception as e:
        print(f"✗ Error importing database components: {e}")
        return False

def test_database_creation():
    print("\nTesting database creation...")
    try:
        # Use a test database file
        test_db_url = "sqlite:///./test_cv_ai.db"
        test_engine = create_engine(test_db_url, connect_args={"check_same_thread": False})
        
        # Import models to register them
        from app.models.candidate import Candidate
        from app.models.parsing_log import ParsingLog
        
        # Create all tables
        Base.metadata.create_all(bind=test_engine)
        print("✓ Database tables created successfully")
        
        # Test session creation
        TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        db = TestSessionLocal()
        db.close()
        print("✓ Database session working correctly")
        
        # Clean up test database
        if os.path.exists("test_cv_ai.db"):
            os.remove("test_cv_ai.db")
            print("✓ Test database cleaned up")
            
        return True
        
    except Exception as e:
        print(f"✗ Database creation test failed: {e}")
        # Clean up if possible
        if os.path.exists("test_cv_ai.db"):
            os.remove("test_cv_ai.db")
        return False

def test_model_functionality():
    print("\nTesting model functionality...")
    try:
        from app.models.candidate import Candidate
        
        # Test candidate creation with hashing
        candidate_data = {
            "full_name": "John Doe",
            "email": "john.doe@example.com",
            "phone_number": "+1234567890",
            "skills": ["Python", "FastAPI", "SQL"],
            "experience_years": 5.0
        }
        
        candidate = Candidate(**candidate_data)
        
        # Check that hashes are created
        if candidate.email_hash and candidate.phone_hash and candidate.name_hash:
            print("✓ Sensitive data hashing working")
        else:
            print("✗ Sensitive data hashing not working")
            return False
            
        print("✓ Candidate model functionality verified")
        return True
        
    except Exception as e:
        print(f"✗ Model functionality test failed: {e}")
        return False

if __name__ == "__main__":
    models_ok = test_database_models()
    creation_ok = test_database_creation()
    functionality_ok = test_model_functionality()
    
    if models_ok and creation_ok and functionality_ok:
        print("\n🎉 STEP 3 COMPLETED SUCCESSFULLY!")
        print("Database models and setup are working correctly.")
        print("SQLite database will be created automatically when the app starts.")
    else:
        print("\n❌ STEP 3 FAILED!")
        print("Please check the database model files above.")