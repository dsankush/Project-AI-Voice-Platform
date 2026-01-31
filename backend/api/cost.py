"""
Cost Management API endpoints
APIs 67-74: Cost tracking, predictions, alerts, optimization
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models.user import User
from models.cost_alert import CostAlert, AlertType, AlertStatus
from services.cost_service import CostService
from utils.database import get_db
from utils.dependencies import get_current_user

router = APIRouter(prefix="/api/cost", tags=["Cost Management"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class CostCalculationRequest(BaseModel):
    duration_minutes: float
    call_count: int = 1
    include_llm: bool = True
    include_voice: bool = True


class BudgetCheckRequest(BaseModel):
    monthly_budget: float


class AlertCreate(BaseModel):
    name: str
    alert_type: AlertType
    threshold_amount: float
    email_notification: bool = True


class AlertUpdate(BaseModel):
    name: Optional[str] = None
    threshold_amount: Optional[float] = None
    email_notification: Optional[bool] = None
    is_enabled: Optional[bool] = None


# ============================================================================
# API 67: GET /api/cost/current - Current Spending
# ============================================================================

@router.get("/current")
def get_current_spending(
    period: str = Query("month", regex="^(today|week|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current spending for different time periods
    
    Periods:
    - today: Spending today
    - week: Spending this week
    - month: Spending this month
    - year: Spending this year
    """
    cost_service = CostService(db, current_user.id)
    return cost_service.get_current_spending(period=period)


# ============================================================================
# API 68: GET /api/cost/history - Cost History
# ============================================================================

@router.get("/history")
def get_cost_history(
    days: int = Query(30, ge=1, le=365),
    group_by: str = Query("day", regex="^(day|week|month)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get cost history over time
    
    Parameters:
    - days: Number of days to look back
    - group_by: Group by day, week, or month
    
    Returns time-series data for costs, calls, and duration
    """
    cost_service = CostService(db, current_user.id)
    return cost_service.get_cost_history(days=days, group_by=group_by)


# ============================================================================
# API 69: POST /api/cost/calculate - Calculate Estimated Cost
# ============================================================================

@router.post("/calculate")
def calculate_cost(
    calculation: CostCalculationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calculate estimated cost for planned calls
    
    Useful for:
    - Budget planning
    - Campaign cost estimation
    - Cost comparison between configurations
    """
    cost_service = CostService(db, current_user.id)
    return cost_service.calculate_estimated_cost(
        duration_minutes=calculation.duration_minutes,
        call_count=calculation.call_count,
        include_llm=calculation.include_llm,
        include_voice=calculation.include_voice
    )


# ============================================================================
# API 70: GET /api/cost/predictions - Cost Predictions
# ============================================================================

@router.get("/predictions")
def get_cost_predictions(
    days_ahead: int = Query(30, ge=1, le=90, description="Days to predict ahead"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Predict future costs based on historical usage
    
    Uses last 30 days of data to predict costs for next N days
    
    Returns:
    - Predicted total cost
    - Predicted call count
    - Confidence level
    - Daily averages
    """
    cost_service = CostService(db, current_user.id)
    return cost_service.predict_costs(days_ahead=days_ahead)


# ============================================================================
# API 71: POST /api/cost/alerts/create - Create Budget Alert
# ============================================================================

@router.post("/alerts/create", status_code=status.HTTP_201_CREATED)
def create_cost_alert(
    alert_data: AlertCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a budget alert
    
    Alert types:
    - daily_limit: Alert when daily spending exceeds threshold
    - weekly_limit: Alert when weekly spending exceeds threshold
    - monthly_limit: Alert when monthly spending exceeds threshold
    - threshold: Alert when total spending reaches threshold
    """
    # Validate threshold
    if alert_data.threshold_amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Threshold amount must be greater than 0"
        )
    
    # Create alert
    new_alert = CostAlert(
        user_id=current_user.id,
        name=alert_data.name,
        alert_type=alert_data.alert_type,
        threshold_amount=alert_data.threshold_amount,
        email_notification=alert_data.email_notification,
        status=AlertStatus.ACTIVE,
        is_enabled=True
    )
    
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    
    return {
        "alert_id": new_alert.id,
        "name": new_alert.name,
        "alert_type": new_alert.alert_type.value,
        "threshold_amount": new_alert.threshold_amount,
        "status": new_alert.status.value,
        "message": "Alert created successfully"
    }


# ============================================================================
# API 72: GET /api/cost/alerts/list - List Budget Alerts
# ============================================================================

@router.get("/alerts/list")
def list_cost_alerts(
    status: Optional[AlertStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all budget alerts for the user
    
    Optional filter by status
    """
    query = db.query(CostAlert).filter(CostAlert.user_id == current_user.id)
    
    if status:
        query = query.filter(CostAlert.status == status)
    
    alerts = query.order_by(CostAlert.created_at.desc()).all()
    
    return {
        "alerts": [
            {
                "id": alert.id,
                "name": alert.name,
                "alert_type": alert.alert_type.value,
                "threshold_amount": alert.threshold_amount,
                "status": alert.status.value,
                "is_enabled": alert.is_enabled,
                "triggered_count": alert.triggered_count,
                "last_triggered_at": alert.last_triggered_at,
                "created_at": alert.created_at
            }
            for alert in alerts
        ],
        "total": len(alerts)
    }


# ============================================================================
# API 73: DELETE /api/cost/alerts/{alert_id} - Delete Budget Alert
# ============================================================================

@router.delete("/alerts/{alert_id}")
def delete_cost_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a budget alert
    """
    alert = db.query(CostAlert).filter(
        CostAlert.id == alert_id,
        CostAlert.user_id == current_user.id
    ).first()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    db.delete(alert)
    db.commit()
    
    return {
        "message": "Alert deleted successfully",
        "alert_id": alert_id
    }


# ============================================================================
# API 74: GET /api/cost/optimize - Cost Optimization Suggestions
# ============================================================================

@router.get("/optimize")
def get_optimization_suggestions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered cost optimization suggestions
    
    Analyzes usage patterns and provides:
    - Actionable recommendations
    - Potential savings
    - Priority levels
    - Specific optimizations for agents, timing, and call quality
    """
    cost_service = CostService(db, current_user.id)
    suggestions = cost_service.get_optimization_suggestions()
    
    # Calculate total potential savings
    total_potential_savings = sum(
        s.get('potential_savings', 0) 
        for s in suggestions 
        if 'potential_savings' in s
    )
    
    return {
        "suggestions": suggestions,
        "total_suggestions": len(suggestions),
        "total_potential_savings": round(total_potential_savings, 2),
        "high_priority": len([s for s in suggestions if s.get('priority') == 'high']),
        "medium_priority": len([s for s in suggestions if s.get('priority') == 'medium']),
        "low_priority": len([s for s in suggestions if s.get('priority') == 'low'])
    }


# ============================================================================
# BONUS APIs
# ============================================================================

@router.put("/alerts/{alert_id}")
def update_cost_alert(
    alert_id: int,
    alert_data: AlertUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a budget alert
    """
    alert = db.query(CostAlert).filter(
        CostAlert.id == alert_id,
        CostAlert.user_id == current_user.id
    ).first()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    # Update fields
    update_data = alert_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(alert, key, value)
    
    db.commit()
    db.refresh(alert)
    
    return {
        "alert_id": alert.id,
        "name": alert.name,
        "threshold_amount": alert.threshold_amount,
        "is_enabled": alert.is_enabled,
        "message": "Alert updated successfully"
    }


@router.post("/budget/check")
def check_budget_status(
    budget_check: BudgetCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check current spending against monthly budget
    
    Returns:
    - Spent vs budget
    - Remaining budget
    - Projected end-of-month spending
    - Budget status (healthy/warning/critical)
    """
    cost_service = CostService(db, current_user.id)
    return cost_service.check_budget_status(monthly_budget=budget_check.monthly_budget)


@router.get("/export")
def export_cost_data(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Export cost data as CSV
    
    Returns cost breakdown for all calls in the specified period
    """
    from datetime import timedelta
    from models.call import Call
    import csv
    import io
    from fastapi.responses import StreamingResponse
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    calls = db.query(Call).filter(
        Call.user_id == current_user.id,
        Call.created_at >= start_date
    ).order_by(Call.created_at.desc()).all()
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Date', 'Call ID', 'Agent ID', 'To Number', 'Duration (seconds)',
        'Cost', 'Status', 'Call Type'
    ])
    
    # Write data
    for call in calls:
        writer.writerow([
            call.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            call.id,
            call.agent_id,
            call.to_number,
            call.duration_seconds or 0,
            call.cost or 0,
            call.status.value,
            call.call_type.value
        ])
    
    # Prepare response
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=cost_data_{datetime.utcnow().strftime('%Y%m%d')}.csv"
        }
    )