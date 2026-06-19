"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - DATABASE SETUP                 ║
║    SQLAlchemy engine, session management & base model        ║
╚══════════════════════════════════════════════════════════════╝
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings


# --- Database Engine ---
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,       # Verify connections before use
    pool_size=10,             # Connection pool size
    max_overflow=20,          # Max overflow connections
    echo=settings.DEBUG       # Log SQL queries in debug mode
)

# --- Session Factory ---
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- Base Model ---
Base = declarative_base()


def get_db():
    """
    Dependency that provides a database session.
    Automatically closes session after request completes.
    
    Usage in FastAPI:
        @router.get("/items")
        def get_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables.
    Call this on application startup.
    """
    Base.metadata.create_all(bind=engine)