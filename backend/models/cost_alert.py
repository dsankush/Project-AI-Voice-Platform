"""
Cost alert model for budget notifications
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.database import Base
import enum


class AlertType(str, enum.Enum):
    DAILY_LIMIT = "daily_limit"
    WEEKLY_LIMIT = "weekly_limit"
    MONTHLY_LIMIT = "monthly_limit"
    THRESHOLD = "threshold"


class AlertStatus(str, enum.Enum):
    ACTIVE = "active"
    TRIGGERED = "triggered"
    RESOLVED = "resolved"
    DISABLED = "disabled"


class CostAlert(Base):
    __tablename__ = "cost_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Alert configuration
    name = Column(String, nullable=False)
    alert_type = Column(Enum(AlertType), nullable=False)
    threshold_amount = Column(Float, nullable=False)
    
    # Status
    status = Column(Enum(AlertStatus), default=AlertStatus.ACTIVE, nullable=False)
    is_enabled = Column(Boolean, default=True)
    
    # Notification settings
    email_notification = Column(Boolean, default=True)
    
    # Tracking
    last_triggered_at = Column(DateTime(timezone=True), nullable=True)
    triggered_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="cost_alerts")
    
    def __repr__(self):
        return f"<CostAlert(id={self.id}, name={self.name}, threshold={self.threshold_amount})>"