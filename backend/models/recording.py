"""
Recording database model
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.database import Base


class Recording(Base):
    __tablename__ = "recordings"
    
    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(Integer, ForeignKey("calls.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Recording details
    recording_url = Column(String, nullable=False)
    duration_seconds = Column(Integer, default=0)
    file_size_bytes = Column(Integer, default=0)
    file_format = Column(String, default="mp3")
    
    # Transcription
    transcription = Column(Text, nullable=True)
    transcription_language = Column(String, nullable=True)
    
    # Analysis
    sentiment = Column(String, nullable=True)  # positive, neutral, negative
    sentiment_score = Column(Float, nullable=True)  # 0-1
    keywords = Column(Text, nullable=True)  # JSON or comma-separated
    
    # Metadata
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    call = relationship("Call", backref="recordings")
    user = relationship("User", backref="recordings")
    
    def __repr__(self):
        return f"<Recording(id={self.id}, call_id={self.call_id})>"