"""
Database connection and session management
"""
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from utils.config import settings

# Create SQLAlchemy engine with Neon-optimized settings
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Check connection health
    pool_size=5,  # Smaller pool for serverless
    max_overflow=10,  # Allow some overflow
    pool_recycle=3600,  # Recycle connections every hour
    echo=settings.DEBUG,  # Log SQL queries in debug mode
    connect_args={
        "sslmode": "require",  # Neon requires SSL
        "connect_timeout": 10  # 10 second timeout
    }
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session
    Usage: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database - create all tables
    """
    print("🔄 Connecting to Neon PostgreSQL database...")
    
    try:
        # Test connection with proper text() wrapper
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connected to PostgreSQL: {version[:70]}...")
        
        # Import all models to register them with Base
        from models.user import User
        from models.agent import Agent
        from models.call import Call
        from models.campaign import Campaign
        from models.team import Team
        from models.recording import Recording
        from models.cost_alert import CostAlert
        from models.report import Report, ScheduledReport
        
        # Create all tables
        print("🔄 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        
    except Exception as e:
        print(f"❌ Database error: {str(e)}")
        raise