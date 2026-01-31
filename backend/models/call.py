from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from utils.database import Base
from datetime import datetime
import enum

class CallStatus(str, enum.Enum):
    QUEUED = "queued"
    RINGING = "ringing"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BUSY = "busy"
    NO_ANSWER = "no-answer"
    CANCELLED = "cancelled"

class CallType(str, enum.Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"

class Call(Base):
    __tablename__ = "calls"

    id = Column(Integer, primary_key=True, index=True)
    omnidim_call_id = Column(String, nullable=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    call_type = Column(SQLEnum(CallType), default=CallType.OUTBOUND)
    to_number = Column(String, nullable=False)
    from_number = Column(String, nullable=True)
    status = Column(SQLEnum(CallStatus), default=CallStatus.QUEUED)
    duration_seconds = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    recording_url = Column(String, nullable=True)
    transcription = Column(Text, nullable=True)
    sentiment = Column(String, nullable=True)
    quality_score = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    tags = Column(String, nullable=True)
    variables = Column(Text, nullable=True)  # Add this if missing
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    agent = relationship("Agent", back_populates="calls")
    user = relationship("User", back_populates="calls")