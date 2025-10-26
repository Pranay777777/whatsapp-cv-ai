# test_step3_clean.py
import os
import sys

def test_database_files():
    print("Testing database file structure...")
    
    required_files = [
        'app\\core\\__init__.py',
        'app\\core\\database.py',
        'app\\models\\__init__.py',
        'app\\models\\candidate.py',
        'app\\models\\parsing_log.py'
    ]
    
    all_good = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ File exists: {file}")
            
            # Check if file has content
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
                if content.strip():
                    print(f"  ✓ File has content: {len(content)} characters")
                else:
                    print(f"  ⚠ File is empty: {file}")
        else:
            print(f"✗ Missing file: {file}")
            all_good = False
    
    return all_good

def test_basic_imports():
    print("\nTesting basic imports...")
    try:
        # Test core database imports
        from app.core.database import Base, engine, SessionLocal
        print("✓ Database core imports successful")
        
        # Test model imports
        from app.models.candidate import Candidate
        from app.models.parsing_log import ParsingLog
        print("✓ Model imports successful")
        
        # Test hashing function
        from app.models.candidate import hash_sensitive_data
        test_hash = hash_sensitive_data("test@example.com")
        if test_hash and len(test_hash) == 64:
            print("✓ Hashing function working")
        else:
            print("✗ Hashing function issue")
            return False
            
        return True
        
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False

def test_sqlite_connection():
    print("\nTesting SQLite connection...")
    try:
        from app.core.database import engine
        from app.models.candidate import Candidate
        from app.models.parsing_log import ParsingLog
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✓ SQLite connection successful")
        
        return True
        
    except Exception as e:
        print(f"✗ SQLite connection failed: {e}")
        return False

if __name__ == "__main__":
    files_ok = test_database_files()
    imports_ok = test_basic_imports()
    connection_ok = test_sqlite_connection()
    
    if files_ok and imports_ok and connection_ok:
        print("\n🎉 STEP 3 COMPLETED SUCCESSFULLY!")
        print("Database models and setup are working correctly.")
        print("SQLite database is ready for use.")
    else:
        print("\n❌ STEP 3 FAILED!")
        print("Please check the errors above.")