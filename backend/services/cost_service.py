"""
Cost management service for tracking, predictions, and optimization
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from models.call import Call, CallStatus
from models.agent import Agent
from models.campaign import Campaign
import logging

logger = logging.getLogger(__name__)


class CostService:
    """
    Service for cost calculations and predictions
    """
    
    # Cost constants (can be made configurable)
    COST_PER_MINUTE_LLM = 0.02  # $0.02 per minute for LLM
    COST_PER_MINUTE_VOICE = 0.01  # $0.01 per minute for voice
    COST_PER_MINUTE_STT = 0.005  # $0.005 per minute for STT
    COST_PER_MINUTE_TTS = 0.005  # $0.005 per minute for TTS
    COST_PER_CALL_BASE = 0.01  # Base cost per call
    
    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id
    
    # ========================================================================
    # CURRENT SPENDING
    # ========================================================================
    
    def get_current_spending(self, period: str = "month") -> Dict:
        """
        Get current spending for different periods
        
        period: today, week, month, year
        """
        now = datetime.utcnow()
        
        if period == "today":
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "week":
            start_date = now - timedelta(days=now.weekday())
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "month":
            start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:  # year
            start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Get total cost
        total_cost = self.db.query(func.sum(Call.cost)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).scalar() or 0
        
        # Get call count
        total_calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).count()
        
        # Get total duration
        total_duration = self.db.query(func.sum(Call.duration_seconds)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).scalar() or 0
        
        # Calculate average
        avg_cost_per_call = total_cost / total_calls if total_calls > 0 else 0
        avg_cost_per_minute = (total_cost / (total_duration / 60)) if total_duration > 0 else 0
        
        return {
            "period": period,
            "start_date": start_date,
            "end_date": now,
            "total_cost": round(float(total_cost), 2),
            "total_calls": total_calls,
            "total_duration_minutes": round(total_duration / 60, 2),
            "avg_cost_per_call": round(avg_cost_per_call, 2),
            "avg_cost_per_minute": round(avg_cost_per_minute, 2)
        }
    
    # ========================================================================
    # COST HISTORY
    # ========================================================================
    
    def get_cost_history(self, days: int = 30, group_by: str = "day") -> Dict:
        """
        Get cost history over time
        
        group_by: day, week, month
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        if group_by == "day":
            date_trunc = func.date(Call.created_at)
        elif group_by == "week":
            date_trunc = func.date(Call.created_at) - func.extract('dow', Call.created_at)
        else:  # month
            date_trunc = func.date_trunc('month', Call.created_at)
        
        # Cost per period
        cost_per_period = self.db.query(
            date_trunc.label('period'),
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls'),
            func.sum(Call.duration_seconds).label('duration')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by('period').order_by('period').all()
        
        history = []
        for period, cost, calls, duration in cost_per_period:
            history.append({
                "period": str(period),
                "cost": round(float(cost or 0), 2),
                "calls": calls,
                "duration_minutes": round((duration or 0) / 60, 2)
            })
        
        return {
            "group_by": group_by,
            "days": days,
            "history": history
        }
    
    # ========================================================================
    # COST CALCULATION
    # ========================================================================
    
    def calculate_estimated_cost(
        self,
        duration_minutes: float,
        call_count: int = 1,
        include_llm: bool = True,
        include_voice: bool = True
    ) -> Dict:
        """
        Calculate estimated cost for a given duration and call count
        """
        cost_per_call = self.COST_PER_CALL_BASE
        
        if include_llm:
            cost_per_call += self.COST_PER_MINUTE_LLM * duration_minutes
        
        if include_voice:
            cost_per_call += self.COST_PER_MINUTE_VOICE * duration_minutes
            cost_per_call += self.COST_PER_MINUTE_STT * duration_minutes
            cost_per_call += self.COST_PER_MINUTE_TTS * duration_minutes
        
        total_cost = cost_per_call * call_count
        
        return {
            "duration_minutes": duration_minutes,
            "call_count": call_count,
            "cost_per_call": round(cost_per_call, 2),
            "total_cost": round(total_cost, 2),
            "breakdown": {
                "base_cost": round(self.COST_PER_CALL_BASE * call_count, 2),
                "llm_cost": round(self.COST_PER_MINUTE_LLM * duration_minutes * call_count, 2) if include_llm else 0,
                "voice_cost": round(self.COST_PER_MINUTE_VOICE * duration_minutes * call_count, 2) if include_voice else 0,
                "stt_cost": round(self.COST_PER_MINUTE_STT * duration_minutes * call_count, 2) if include_voice else 0,
                "tts_cost": round(self.COST_PER_MINUTE_TTS * duration_minutes * call_count, 2) if include_voice else 0
            }
        }
    
    # ========================================================================
    # COST PREDICTIONS
    # ========================================================================
    
    def predict_costs(self, days_ahead: int = 30) -> Dict:
        """
        Predict costs for the next N days based on historical data
        """
        # Get last 30 days of data
        lookback_days = 30
        start_date = datetime.utcnow() - timedelta(days=lookback_days)
        
        # Calculate daily average
        daily_cost = self.db.query(
            func.date(Call.created_at).label('date'),
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by('date').all()
        
        if not daily_cost:
            return {
                "prediction_days": days_ahead,
                "predicted_cost": 0,
                "confidence": "low",
                "note": "Insufficient historical data for prediction"
            }
        
        # Calculate averages
        avg_daily_cost = sum(cost for _, cost, _ in daily_cost) / len(daily_cost)
        avg_daily_calls = sum(calls for _, _, calls in daily_cost) / len(daily_cost)
        
        # Predict
        predicted_cost = avg_daily_cost * days_ahead
        predicted_calls = int(avg_daily_calls * days_ahead)
        
        # Confidence based on data consistency
        cost_variance = sum((cost - avg_daily_cost) ** 2 for _, cost, _ in daily_cost) / len(daily_cost)
        confidence = "high" if cost_variance < avg_daily_cost * 0.5 else "medium"
        
        return {
            "prediction_days": days_ahead,
            "predicted_cost": round(predicted_cost, 2),
            "predicted_calls": predicted_calls,
            "avg_daily_cost": round(avg_daily_cost, 2),
            "avg_daily_calls": int(avg_daily_calls),
            "confidence": confidence,
            "based_on_days": lookback_days
        }
    
    # ========================================================================
    # COST OPTIMIZATION
    # ========================================================================
    
    def get_optimization_suggestions(self) -> List[Dict]:
        """
        Get cost optimization suggestions based on usage patterns
        """
        suggestions = []
        
        # Analyze last 30 days
        start_date = datetime.utcnow() - timedelta(days=30)
        
        calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).all()
        
        if not calls:
            return suggestions
        
        # 1. Check for failed calls
        failed_calls = len([c for c in calls if c.status in [CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER]])
        total_calls = len(calls)
        failed_rate = failed_calls / total_calls if total_calls > 0 else 0
        
        if failed_rate > 0.2:  # More than 20% failed
            wasted_cost = sum(c.cost for c in calls if c.status in [CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER])
            suggestions.append({
                "type": "reduce_failures",
                "priority": "high",
                "title": "High Call Failure Rate",
                "description": f"You have a {failed_rate*100:.1f}% call failure rate. Implementing better call timing and number validation could save you ${wasted_cost:.2f}",
                "potential_savings": round(wasted_cost, 2)
            })
        
        # 2. Check for very long calls
        long_calls = [c for c in calls if c.duration_seconds and c.duration_seconds > 600]  # >10 minutes
        if len(long_calls) > total_calls * 0.1:  # More than 10% are long calls
            avg_long_cost = sum(c.cost for c in long_calls) / len(long_calls)
            suggestions.append({
                "type": "optimize_duration",
                "priority": "medium",
                "title": "Long Call Durations",
                "description": f"{len(long_calls)} calls exceeded 10 minutes. Consider implementing conversation time limits to reduce costs.",
                "potential_savings": round(avg_long_cost * len(long_calls) * 0.3, 2)  # Assume 30% reduction
            })
        
        # 3. Check for high-cost agents
        agent_costs = self.db.query(
            Agent.id,
            Agent.name,
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls')
        ).join(Call, Call.agent_id == Agent.id).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by(Agent.id, Agent.name).all()
        
        if agent_costs:
            max_cost_agent = max(agent_costs, key=lambda x: x[2])
            avg_cost = sum(cost for _, _, cost, _ in agent_costs) / len(agent_costs)
            
            if max_cost_agent[2] > avg_cost * 2:  # One agent costs 2x average
                suggestions.append({
                    "type": "optimize_agent",
                    "priority": "medium",
                    "title": "High-Cost Agent Detected",
                    "description": f"Agent '{max_cost_agent[1]}' costs ${max_cost_agent[2]:.2f}, significantly more than average. Consider reviewing its configuration.",
                    "agent_id": max_cost_agent[0],
                    "agent_name": max_cost_agent[1]
                })
        
        # 4. Check for off-peak opportunities
        hourly_distribution = {}
        for call in calls:
            hour = call.created_at.hour
            if hour not in hourly_distribution:
                hourly_distribution[hour] = 0
            hourly_distribution[hour] += 1
        
        peak_hours = [h for h, count in hourly_distribution.items() if count > total_calls / 24 * 2]
        if peak_hours:
            suggestions.append({
                "type": "shift_timing",
                "priority": "low",
                "title": "Peak Hour Usage",
                "description": f"Most calls occur during {len(peak_hours)} peak hours. Consider scheduling non-urgent calls during off-peak times.",
                "peak_hours": peak_hours
            })
        
        return suggestions
    
    # ========================================================================
    # BUDGET TRACKING
    # ========================================================================
    
    def check_budget_status(self, monthly_budget: float) -> Dict:
        """
        Check current spending against monthly budget
        """
        # Get current month spending
        now = datetime.utcnow()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        spent_this_month = self.db.query(func.sum(Call.cost)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_of_month
        ).scalar() or 0
        
        spent_this_month = float(spent_this_month)
        
        # Calculate remaining
        remaining = monthly_budget - spent_this_month
        percentage_used = (spent_this_month / monthly_budget * 100) if monthly_budget > 0 else 0
        
        # Predict end of month
        days_in_month = 30  # Simplified
        days_elapsed = now.day
        days_remaining = days_in_month - days_elapsed
        
        daily_average = spent_this_month / days_elapsed if days_elapsed > 0 else 0
        projected_total = spent_this_month + (daily_average * days_remaining)
        projected_overage = max(0, projected_total - monthly_budget)
        
        # Status
        if percentage_used < 75:
            status = "healthy"
        elif percentage_used < 90:
            status = "warning"
        else:
            status = "critical"
        
        return {
            "monthly_budget": monthly_budget,
            "spent_this_month": round(spent_this_month, 2),
            "remaining": round(remaining, 2),
            "percentage_used": round(percentage_used, 2),
            "status": status,
            "days_elapsed": days_elapsed,
            "days_remaining": days_remaining,
            "daily_average": round(daily_average, 2),
            "projected_month_end": round(projected_total, 2),
            "projected_overage": round(projected_overage, 2)
        }