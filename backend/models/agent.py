"""
Agent metadata model (stores additional data beyond OmniDimension)
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.database import Base

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    omnidim_agent_id = Column(String, unique=True, index=True, nullable=False)  # OmniDimension agent ID
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Metadata
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Statistics (calculated)
    total_calls = Column(Integer, default=0)
    total_duration_seconds = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    success_rate = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="agents")
    calls = relationship("Call", back_populates="agent", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Agent(id={self.id}, name={self.name}, omnidim_id={self.omnidim_agent_id})>"