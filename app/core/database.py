from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Force SQLite and prevent PostgreSQL imports
os.environ.setdefault('SQLALCHEMY_SILENCE_UBER_WARNING', '1')

# Use SQLite directly
DATABASE_URL = "sqlite:///./cv_ai.db"

# Create SQLite engine with explicit configuration
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False},
    pool_pre_ping=False,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    print("Initializing database...")
    # Import models here to ensure they are registered with SQLAlchemy
    from app.models.candidate import Candidate
    from app.models.parsing_log import ParsingLog
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_connection():
    """Test database connection"""
    try:
        with engine.connect() as conn:
            # Use text() for raw SQL in SQLAlchemy 2.0
            result = conn.execute(text("SELECT 1"))
            return True
    except Exception as e:
        print(f"Database connection test failed: {e}")
        return False