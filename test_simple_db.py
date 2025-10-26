# test_simple_db.py
import os
import sys

print("=== SIMPLE DATABASE TEST ===")

# Test 1: Basic SQLAlchemy without our models
print("1. Testing basic SQLAlchemy...")
try:
    from sqlalchemy import create_engine, Column, Integer, String
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker
    
    # Test SQLite directly
    engine = create_engine("sqlite:///./test_simple.db", connect_args={"check_same_thread": False})
    Base = declarative_base()
    
    class TestModel(Base):
        __tablename__ = "test_table"
        id = Column(Integer, primary_key=True)
        name = Column(String)
    
    Base.metadata.create_all(bind=engine)
    print("✓ Basic SQLAlchemy with SQLite works!")
    
    # Clean up
    if os.path.exists("test_simple.db"):
        os.remove("test_simple.db")
        
except Exception as e:
    print(f"✗ Basic SQLAlchemy failed: {e}")

# Test 2: Our database setup
print("2. Testing our database setup...")
try:
    from app.core.database import engine, Base, init_db
    
    # Test connection
    with engine.connect() as conn:
        result = conn.execute("SELECT 1")
        print("✓ Database connection works!")
    
    # Test table creation
    init_db()
    print("✓ Database initialization works!")
    
except Exception as e:
    print(f"✗ Our database setup failed: {e}")

# Test 3: Our models
print("3. Testing our models...")
try:
    from app.models.candidate import Candidate
    from app.models.parsing_log import ParsingLog
    print("✓ Model imports work!")
    
    # Test hashing
    from app.models.candidate import hash_sensitive_data
    test_hash = hash_sensitive_data("test@example.com")
    if len(test_hash) == 64:
        print("✓ Hashing function works!")
    else:
        print("✗ Hashing function issue")
        
except Exception as e:
    print(f"✗ Model test failed: {e}")

print("=== TEST COMPLETE ===")