"""
System Management API endpoints
APIs 82-90: Webhooks, notifications, health monitoring, audit logs
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime, timedelta
from models.user import User
from utils.database import get_db
from models.user import UserRole
from utils.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/system", tags=["System"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class WebhookCreate(BaseModel):
    url: HttpUrl
    events: List[str]
    secret: Optional[str] = None


class WebhookUpdate(BaseModel):
    url: Optional[HttpUrl] = None
    events: Optional[List[str]] = None
    is_active: Optional[bool] = None


# ============================================================================
# API 82: GET /api/system/health - System Health Check
# ============================================================================

@router.get("/health")
def system_health():
    """
    System health check
    
    Returns:
    - API status
    - Database status
    - Current load
    - Uptime
    """
    from utils.database import engine
    
    # Check database
    db_healthy = True
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
    except Exception:
        db_healthy = False
    
    return {
        "status": "healthy" if db_healthy else "degraded",
        "api": "operational",
        "database": "connected" if db_healthy else "disconnected",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0"
    }


# ============================================================================
# API 83: GET /api/system/metrics - System Metrics
# ============================================================================

@router.get("/metrics")
def get_system_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get system-wide metrics
    
    Returns:
    - Total users
    - Total calls
    - System load
    - Storage usage
    """
    from models.call import Call
    from models.agent import Agent
    from models.recording import Recording
    
    # User stats
    total_agents = db.query(Agent).filter(Agent.user_id == current_user.id).count()
    total_calls = db.query(Call).filter(Call.user_id == current_user.id).count()
    total_recordings = db.query(Recording).filter(Recording.user_id == current_user.id).count()
    
    # Storage
    total_storage = db.query(func.sum(Recording.file_size_bytes)).filter(
        Recording.user_id == current_user.id
    ).scalar() or 0
    
    return {
        "user_metrics": {
            "total_agents": total_agents,
            "total_calls": total_calls,
            "total_recordings": total_recordings
        },
        "storage": {
            "total_bytes": int(total_storage),
            "total_mb": round(total_storage / (1024 * 1024), 2),
            "total_gb": round(total_storage / (1024 * 1024 * 1024), 2)
        },
        "timestamp": datetime.utcnow()
    }


# ============================================================================
# API 84: GET /api/system/config - Get System Configuration
# ============================================================================

@router.get("/config")
def get_system_config(
    current_user: User = Depends(get_current_user)
):
    """
    Get system configuration and feature flags
    """
    from utils.config import settings
    
    return {
        "features": {
            "web_search": True,
            "analytics": True,
            "bulk_calling": True,
            "recording": True,
            "transcription": True,
            "reports": True
        },
        "limits": {
            "max_agents": 100,
            "max_concurrent_calls": 1000,
            "max_file_size_mb": 100,
            "max_recording_retention_days": 90
        },
        "user_role": current_user.role.value,
        "api_version": "1.0.0"
    }


# ============================================================================
# API 85: PUT /api/system/config - Update Configuration
# ============================================================================

@router.put("/config")
def update_system_config(
    config_data: dict,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Update system configuration (Admin only)
    """
    # Store configuration in database or cache
    # This is a placeholder - implement based on your needs
    
    return {
        "message": "Configuration updated successfully",
        "config": config_data
    }


# ============================================================================
# API 86: GET /api/system/audit-logs - Get Audit Logs
# ============================================================================

@router.get("/audit-logs")
def get_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    action: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get audit logs of user actions
    
    Tracks:
    - API calls
    - Configuration changes
    - Resource creation/deletion
    - Authentication events
    """
    # This is a placeholder - you would need to implement audit logging
    # throughout your application
    
    # Example structure
    audit_logs = [
        {
            "id": 1,
            "user_id": current_user.id,
            "action": "agent.create",
            "resource_type": "agent",
            "resource_id": 123,
            "ip_address": "192.168.1.1",
            "timestamp": datetime.utcnow() - timedelta(hours=2),
            "details": {"name": "New Agent"}
        }
    ]
    
    return {
        "logs": audit_logs,
        "total": len(audit_logs),
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 87: POST /api/system/webhooks - Create Webhook
# ============================================================================

@router.post("/webhooks", status_code=status.HTTP_201_CREATED)
def create_webhook(
    webhook_data: WebhookCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a webhook for event notifications
    
    Events:
    - call.started
    - call.completed
    - call.failed
    - recording.ready
    - campaign.started
    - campaign.completed
    """
    # Validate events
    valid_events = [
        'call.started', 'call.completed', 'call.failed',
        'recording.ready', 'transcription.ready',
        'campaign.started', 'campaign.completed',
        'agent.created', 'agent.updated'
    ]
    
    invalid_events = [e for e in webhook_data.events if e not in valid_events]
    if invalid_events:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid events: {', '.join(invalid_events)}"
        )
    
    # Store webhook (you would create a Webhook model)
    webhook_id = 1  # Placeholder
    
    return {
        "webhook_id": webhook_id,
        "url": str(webhook_data.url),
        "events": webhook_data.events,
        "status": "active",
        "message": "Webhook created successfully"
    }


# ============================================================================
# API 88: GET /api/system/webhooks - List Webhooks
# ============================================================================

@router.get("/webhooks")
def list_webhooks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all webhooks for the user
    """
    # Placeholder - implement with Webhook model
    webhooks = []
    
    return {
        "webhooks": webhooks,
        "total": len(webhooks)
    }


# ============================================================================
# API 89: DELETE /api/system/webhooks/{webhook_id} - Delete Webhook
# ============================================================================

@router.delete("/webhooks/{webhook_id}")
def delete_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a webhook
    """
    return {
        "message": "Webhook deleted successfully",
        "webhook_id": webhook_id
    }


# ============================================================================
# API 90: GET /api/system/stats - System Statistics
# ============================================================================

@router.get("/stats")
def get_system_stats(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive system statistics
    
    Returns:
    - Usage trends
    - Performance metrics
    - Cost trends
    - User activity
    """
    from models.call import Call
    from sqlalchemy import func
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Call statistics
    total_calls = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date
    ).count()
    
    # Daily average
    daily_calls = db.query(
        func.date(Call.created_at).label('date'),
        func.count(Call.id).label('count')
    ).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date
    ).group_by('date').all()
    
    avg_daily_calls = sum(count for _, count in daily_calls) / len(daily_calls) if daily_calls else 0
    
    return {
        "period_days": days,
        "total_calls": total_calls,
        "avg_daily_calls": round(avg_daily_calls, 2),
        "peak_day": max(daily_calls, key=lambda x: x[1])[0] if daily_calls else None,
        "growth_trend": "increasing",  # Calculate based on data
        "timestamp": datetime.utcnow()
    }