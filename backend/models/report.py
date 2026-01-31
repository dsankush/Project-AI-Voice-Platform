"""
Report model for generated reports
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.database import Base
import enum


class ReportType(str, enum.Enum):
    CALLS = "calls"
    COST = "cost"
    PERFORMANCE = "performance"
    CAMPAIGN = "campaign"
    CUSTOM = "custom"


class ReportFormat(str, enum.Enum):
    CSV = "csv"
    PDF = "pdf"
    EXCEL = "excel"
    JSON = "json"


class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Report details
    name = Column(String, nullable=False)
    report_type = Column(Enum(ReportType), nullable=False)
    report_format = Column(Enum(ReportFormat), nullable=False)
    
    # Filters (stored as JSON string)
    filters = Column(Text, nullable=True)
    
    # File info
    file_url = Column(String, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    
    # Status
    status = Column(Enum(ReportStatus), default=ReportStatus.PENDING, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", backref="reports")
    
    def __repr__(self):
        return f"<Report(id={self.id}, type={self.report_type}, status={self.status})>"


class ScheduledReport(Base):
    __tablename__ = "scheduled_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Schedule details
    name = Column(String, nullable=False)
    report_type = Column(Enum(ReportType), nullable=False)
    report_format = Column(Enum(ReportFormat), nullable=False)
    
    # Frequency
    frequency = Column(String, nullable=False)  # daily, weekly, monthly
    
    # Filters
    filters = Column(Text, nullable=True)
    
    # Email settings
    email_recipients = Column(Text, nullable=False)  # Comma-separated emails
    
    # Status
    is_active = Column(Boolean, default=True)
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    next_run_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="scheduled_reports")
    
    def __repr__(self):
        return f"<ScheduledReport(id={self.id}, name={self.name}, frequency={self.frequency})>"