"""
Analytics & Metrics API endpoints
APIs 55-66: Dashboard metrics, trends, performance analysis
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
from models.user import User
from services.analytics_service import AnalyticsService
from utils.database import get_db
from utils.dependencies import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class DateRangeRequest(BaseModel):
    start_date: datetime
    end_date: datetime
    agent_id: Optional[int] = None


class AgentComparisonRequest(BaseModel):
    agent_ids: List[int]
    days: int = 30


# ============================================================================
# API 55: GET /api/analytics/dashboard - Main Dashboard Metrics
# ============================================================================

@router.get("/dashboard")
def get_dashboard_metrics(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get overview metrics for dashboard
    
    Returns:
    - Total calls, active calls
    - Success rate
    - Average call duration
    - Total cost
    - Today's statistics
    """
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_dashboard_metrics(days=days)


# ============================================================================
# API 56: GET /api/analytics/calls - Call Analytics
# ============================================================================

@router.post("/calls")
def get_call_analytics(
    date_range: DateRangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed call analytics for a date range
    
    Returns:
    - Status distribution
    - Call type distribution
    - Duration statistics
    - Cost statistics
    - Sentiment distribution
    """
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_call_analytics(
        start_date=date_range.start_date,
        end_date=date_range.end_date,
        agent_id=date_range.agent_id
    )


# ============================================================================
# API 57: GET /api/analytics/calls/trends - Call Trends Over Time
# ============================================================================

@router.get("/calls/trends")
def get_call_trends(
    days: int = Query(30, ge=1, le=365),
    group_by: str = Query("day", regex="^(day|week|month)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get call trends over time
    
    Parameters:
    - days: Number of days to analyze
    - group_by: Group by day, week, or month
    
    Returns time-series data for:
    - Total calls
    - Success rate
    - Total cost
    """
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_call_trends(days=days, group_by=group_by)


# ============================================================================
# API 58: GET /api/analytics/agents - All Agents Performance
# ============================================================================

@router.get("/agents")
def get_all_agents_performance(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get performance metrics for all agents
    
    Returns list of agents with their performance metrics
    """
    from models.agent import Agent
    
    # Get all user's agents
    agents = db.query(Agent).filter(Agent.user_id == current_user.id).all()
    
    analytics = AnalyticsService(db, current_user.id)
    
    all_performance = []
    for agent in agents:
        performance = analytics.get_agent_performance(agent.id, days=days)
        if performance:
            all_performance.append(performance)
    
    # Sort by total calls
    all_performance.sort(key=lambda x: x['total_calls'], reverse=True)
    
    return {
        "period_days": days,
        "total_agents": len(all_performance),
        "agents": all_performance
    }


# ============================================================================
# API 59: GET /api/analytics/agents/{agent_id} - Specific Agent Analytics
# ============================================================================

@router.get("/agents/{agent_id}")
def get_agent_analytics(
    agent_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed performance metrics for a specific agent
    
    Returns:
    - Total calls, success rate
    - Average duration and cost
    - Sentiment score
    - Quality score
    """
    # Verify agent belongs to user
    from models.agent import Agent
    agent = db.query(Agent).filter(
        Agent.id == agent_id,
        Agent.user_id == current_user.id
    ).first()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_agent_performance(agent_id, days=days)


# ============================================================================
# API 60: GET /api/analytics/campaigns - Campaign Analytics
# ============================================================================

@router.get("/campaigns")
def get_campaign_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get analytics for campaigns
    
    Returns:
    - Total campaigns (active, completed)
    - Total contacts and calls
    - Success rate
    - Total cost
    """
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_campaign_analytics(days=days)


# ============================================================================
# API 61: GET /api/analytics/cost - Cost Analytics
# ============================================================================

@router.get("/cost")
def get_cost_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get overall cost analytics
    
    Returns:
    - Total cost for period
    - Average cost per call
    - Cost trends
    """
    analytics = AnalyticsService(db, current_user.id)
    metrics = analytics.get_dashboard_metrics(days=days)
    
    # Get cost trends
    trends = analytics.get_call_trends(days=days, group_by="day")
    
    return {
        "period_days": days,
        "total_cost": metrics['total_cost'],
        "cost_per_call": metrics['cost_per_call'],
        "cost_today": metrics['cost_today'],
        "daily_trends": trends['data']
    }


# ============================================================================
# API 62: GET /api/analytics/cost/breakdown - Cost Breakdown
# ============================================================================

@router.get("/cost/breakdown")
def get_cost_breakdown(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed cost breakdown
    
    Breakdown by:
    - Agent
    - Call type (inbound/outbound)
    - Call status
    """
    analytics = AnalyticsService(db, current_user.id)
    return analytics.get_cost_breakdown(days=days)


# ============================================================================
# API 63: GET /api/analytics/realtime - Real-time Metrics
# ============================================================================

@router.get("/realtime")
def get_realtime_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get real-time metrics (last 1 hour)
    
    Returns:
    - Active calls right now
    - Calls in last hour
    - Cost in last hour
    - Success rate in last hour
    """
    from models.call import Call, CallStatus
    from sqlalchemy import func
    
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    
    # Active calls
    active_calls = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.status.in_([CallStatus.INITIATED, CallStatus.RINGING, CallStatus.IN_PROGRESS])
    ).count()
    
    # Last hour metrics
    recent_calls = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.created_at >= one_hour_ago
    ).all()
    
    total_recent = len(recent_calls)
    completed_recent = len([c for c in recent_calls if c.status == CallStatus.COMPLETED])
    failed_recent = len([c for c in recent_calls if c.status in [CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER]])
    
    success_rate = (completed_recent / (completed_recent + failed_recent) * 100) if (completed_recent + failed_recent) > 0 else 0
    
    cost_recent = sum([c.cost for c in recent_calls if c.cost])
    
    return {
        "timestamp": datetime.utcnow(),
        "active_calls": active_calls,
        "last_hour": {
            "total_calls": total_recent,
            "completed_calls": completed_recent,
            "failed_calls": failed_recent,
            "success_rate": round(success_rate, 2),
            "total_cost": round(cost_recent, 2)
        }
    }


# ============================================================================
# API 64: GET /api/analytics/sentiment - Sentiment Analysis
# ============================================================================

@router.get("/sentiment")
def get_sentiment_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get sentiment analysis across all calls
    
    Returns:
    - Overall sentiment distribution
    - Sentiment trends over time
    - Sentiment by agent
    """
    from models.call import Call
    from models.agent import Agent
    from sqlalchemy import func
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    calls = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date
    ).all()
    
    # Overall distribution
    total_with_sentiment = len([c for c in calls if c.sentiment])
    sentiment_distribution = {
        "positive": len([c for c in calls if c.sentiment == "positive"]),
        "neutral": len([c for c in calls if c.sentiment == "neutral"]),
        "negative": len([c for c in calls if c.sentiment == "negative"]),
        "unknown": len([c for c in calls if not c.sentiment])
    }
    
    # Percentage
    sentiment_percentages = {}
    for sentiment, count in sentiment_distribution.items():
        sentiment_percentages[sentiment] = round(count / len(calls) * 100, 2) if len(calls) > 0 else 0
    
    # Sentiment by agent
    sentiment_by_agent = db.query(
        Agent.id,
        Agent.name,
        func.sum(func.case((Call.sentiment == 'positive', 1), else_=0)).label('positive'),
        func.sum(func.case((Call.sentiment == 'neutral', 1), else_=0)).label('neutral'),
        func.sum(func.case((Call.sentiment == 'negative', 1), else_=0)).label('negative'),
        func.count(Call.id).label('total')
    ).join(Call, Call.agent_id == Agent.id).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date
    ).group_by(Agent.id, Agent.name).all()
    
    agent_sentiment = []
    for agent_id, name, positive, neutral, negative, total in sentiment_by_agent:
        positive_rate = (positive / total * 100) if total > 0 else 0
        agent_sentiment.append({
            "agent_id": agent_id,
            "agent_name": name,
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
            "total": total,
            "positive_rate": round(positive_rate, 2)
        })
    
    return {
        "period_days": days,
        "total_calls": len(calls),
        "calls_with_sentiment": total_with_sentiment,
        "distribution": sentiment_distribution,
        "percentages": sentiment_percentages,
        "by_agent": agent_sentiment
    }


# ============================================================================
# API 65: POST /api/analytics/compare - Compare Agents
# ============================================================================

@router.post("/compare")
def compare_agents(
    comparison_request: AgentComparisonRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Compare performance of multiple agents
    
    Returns side-by-side comparison of:
    - Call volume
    - Success rate
    - Average duration
    - Cost metrics
    - Sentiment scores
    """
    if len(comparison_request.agent_ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least 2 agents required for comparison"
        )
    
    if len(comparison_request.agent_ids) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 10 agents for comparison"
        )
    
    # Verify all agents belong to user
    from models.agent import Agent
    agents = db.query(Agent).filter(
        Agent.id.in_(comparison_request.agent_ids),
        Agent.user_id == current_user.id
    ).all()
    
    if len(agents) != len(comparison_request.agent_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more agents not found"
        )
    
    analytics = AnalyticsService(db, current_user.id)
    comparison = analytics.compare_agents(
        comparison_request.agent_ids,
        days=comparison_request.days
    )
    
    return {
        "period_days": comparison_request.days,
        "agents_compared": len(comparison),
        "comparison": comparison
    }


# ============================================================================
# API 66: POST /api/analytics/custom - Custom Analytics Query
# ============================================================================

@router.post("/custom")
def custom_analytics_query(
    start_date: datetime,
    end_date: datetime,
    metrics: List[str] = Query(..., description="Metrics to calculate: calls, cost, duration, success_rate, sentiment"),
    group_by: Optional[str] = Query(None, regex="^(agent|call_type|status|day|week|month)$"),
    agent_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Custom analytics query with flexible parameters
    
    Allows users to:
    - Select specific metrics
    - Group by different dimensions
    - Filter by agent or date range
    """
    from models.call import Call, CallStatus, CallType
    from models.agent import Agent
    from sqlalchemy import func, case
    
    # Build base query
    query = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date,
        Call.created_at <= end_date
    )
    
    if agent_id:
        query = query.filter(Call.agent_id == agent_id)
    
    # Calculate requested metrics
    results = {}
    
    if "calls" in metrics:
        results["total_calls"] = query.count()
    
    if "cost" in metrics:
        total_cost = query.with_entities(func.sum(Call.cost)).scalar() or 0
        results["total_cost"] = round(float(total_cost), 2)
    
    if "duration" in metrics:
        total_duration = query.with_entities(func.sum(Call.duration_seconds)).scalar() or 0
        avg_duration = query.with_entities(func.avg(Call.duration_seconds)).scalar() or 0
        results["total_duration_seconds"] = int(total_duration)
        results["avg_duration_seconds"] = round(float(avg_duration), 2)
    
    if "success_rate" in metrics:
        total = query.count()
        completed = query.filter(Call.status == CallStatus.COMPLETED).count()
        results["success_rate"] = round((completed / total * 100), 2) if total > 0 else 0
    
    if "sentiment" in metrics:
        calls = query.all()
        positive = len([c for c in calls if c.sentiment == "positive"])
        neutral = len([c for c in calls if c.sentiment == "neutral"])
        negative = len([c for c in calls if c.sentiment == "negative"])
        results["sentiment_distribution"] = {
            "positive": positive,
            "neutral": neutral,
            "negative": negative
        }
    
    # Group by if specified
    if group_by:
        grouped_data = []
        
        if group_by == "agent":
            grouped = db.query(
                Agent.id,
                Agent.name,
                func.count(Call.id).label('count'),
                func.sum(Call.cost).label('cost')
            ).join(Call, Call.agent_id == Agent.id).filter(
                Call.user_id == current_user.id,
                Call.created_at >= start_date,
                Call.created_at <= end_date
            ).group_by(Agent.id, Agent.name).all()
            
            for agent_id, name, count, cost in grouped:
                grouped_data.append({
                    "agent_id": agent_id,
                    "agent_name": name,
                    "calls": count,
                    "cost": round(float(cost or 0), 2)
                })
        
        elif group_by == "call_type":
            grouped = query.with_entities(
                Call.call_type,
                func.count(Call.id).label('count'),
                func.sum(Call.cost).label('cost')
            ).group_by(Call.call_type).all()
            
            for call_type, count, cost in grouped:
                grouped_data.append({
                    "call_type": call_type.value,
                    "calls": count,
                    "cost": round(float(cost or 0), 2)
                })
        
        elif group_by == "status":
            grouped = query.with_entities(
                Call.status,
                func.count(Call.id).label('count')
            ).group_by(Call.status).all()
            
            for status, count in grouped:
                grouped_data.append({
                    "status": status.value,
                    "calls": count
                })
        
        results["grouped_by"] = group_by
        results["grouped_data"] = grouped_data
    
    return {
        "period": {
            "start_date": start_date,
            "end_date": end_date
        },
        "metrics_requested": metrics,
        "results": results
    }