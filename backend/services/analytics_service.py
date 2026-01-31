"""
Analytics service for calculating metrics, trends, and insights
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_, case
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from models.call import Call, CallStatus, CallType
from models.agent import Agent
from models.campaign import Campaign, CampaignStatus
from models.recording import Recording
import logging

logger = logging.getLogger(__name__)


class AnalyticsService:
    """
    Service for analytics calculations
    """
    
    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id
    
    # ========================================================================
    # DASHBOARD METRICS
    # ========================================================================
    
    def get_dashboard_metrics(self, days: int = 30) -> Dict:
        """
        Get overview metrics for dashboard
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Total calls
        total_calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).count()
        
        # Active calls
        active_calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.status.in_([CallStatus.INITIATED, CallStatus.RINGING, CallStatus.IN_PROGRESS])
        ).count()
        
        # Completed calls
        completed_calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.status == CallStatus.COMPLETED,
            Call.created_at >= start_date
        ).count()
        
        # Failed calls
        failed_calls = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.status.in_([CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER]),
            Call.created_at >= start_date
        ).count()
        
        # Success rate
        total_processed = completed_calls + failed_calls
        success_rate = (completed_calls / total_processed * 100) if total_processed > 0 else 0
        
        # Average call duration
        avg_duration = self.db.query(func.avg(Call.duration_seconds)).filter(
            Call.user_id == self.user_id,
            Call.status == CallStatus.COMPLETED,
            Call.created_at >= start_date
        ).scalar() or 0
        
        # Total cost
        total_cost = self.db.query(func.sum(Call.cost)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).scalar() or 0
        
        # Today's calls
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        calls_today = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= today_start
        ).count()
        
        # Today's cost
        cost_today = self.db.query(func.sum(Call.cost)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= today_start
        ).scalar() or 0
        
        return {
            "period_days": days,
            "total_calls": total_calls,
            "active_calls": active_calls,
            "completed_calls": completed_calls,
            "failed_calls": failed_calls,
            "success_rate": round(success_rate, 2),
            "avg_call_duration_seconds": round(avg_duration, 2),
            "total_cost": round(total_cost, 2),
            "calls_today": calls_today,
            "cost_today": round(cost_today, 2),
            "cost_per_call": round(total_cost / total_calls, 2) if total_calls > 0 else 0
        }
    
    # ========================================================================
    # CALL ANALYTICS
    # ========================================================================
    
    def get_call_analytics(
        self,
        start_date: datetime,
        end_date: datetime,
        agent_id: Optional[int] = None
    ) -> Dict:
        """
        Get detailed call analytics for a date range
        """
        query = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date,
            Call.created_at <= end_date
        )
        
        if agent_id:
            query = query.filter(Call.agent_id == agent_id)
        
        calls = query.all()
        
        # Calculate metrics
        total_calls = len(calls)
        
        status_distribution = {}
        for status in CallStatus:
            status_distribution[status.value] = len([c for c in calls if c.status == status])
        
        call_type_distribution = {
            "inbound": len([c for c in calls if c.call_type == CallType.INBOUND]),
            "outbound": len([c for c in calls if c.call_type == CallType.OUTBOUND])
        }
        
        # Duration statistics
        durations = [c.duration_seconds for c in calls if c.duration_seconds]
        avg_duration = sum(durations) / len(durations) if durations else 0
        max_duration = max(durations) if durations else 0
        min_duration = min(durations) if durations else 0
        
        # Cost statistics
        costs = [c.cost for c in calls if c.cost]
        total_cost = sum(costs)
        avg_cost = total_cost / len(costs) if costs else 0
        
        # Sentiment distribution
        sentiment_distribution = {
            "positive": len([c for c in calls if c.sentiment == "positive"]),
            "neutral": len([c for c in calls if c.sentiment == "neutral"]),
            "negative": len([c for c in calls if c.sentiment == "negative"]),
            "unknown": len([c for c in calls if not c.sentiment])
        }
        
        return {
            "period": {
                "start_date": start_date,
                "end_date": end_date
            },
            "total_calls": total_calls,
            "status_distribution": status_distribution,
            "call_type_distribution": call_type_distribution,
            "duration_stats": {
                "average_seconds": round(avg_duration, 2),
                "max_seconds": max_duration,
                "min_seconds": min_duration,
                "total_hours": round(sum(durations) / 3600, 2) if durations else 0
            },
            "cost_stats": {
                "total": round(total_cost, 2),
                "average": round(avg_cost, 2),
                "per_minute": round(total_cost / (sum(durations) / 60), 2) if sum(durations) > 0 else 0
            },
            "sentiment_distribution": sentiment_distribution
        }
    
    # ========================================================================
    # CALL TRENDS
    # ========================================================================
    
    def get_call_trends(self, days: int = 30, group_by: str = "day") -> Dict:
        """
        Get call trends over time
        
        group_by: day, week, month
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        if group_by == "day":
            date_trunc = func.date(Call.created_at)
        elif group_by == "week":
            date_trunc = func.date(Call.created_at) - extract('dow', Call.created_at)
        else:  # month
            date_trunc = func.date_trunc('month', Call.created_at)
        
        # Calls per period
        calls_per_period = self.db.query(
            date_trunc.label('period'),
            func.count(Call.id).label('count')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by('period').order_by('period').all()
        
        # Success rate per period
        success_per_period = self.db.query(
            date_trunc.label('period'),
            func.sum(case((Call.status == CallStatus.COMPLETED, 1), else_=0)).label('completed'),
            func.count(Call.id).label('total')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by('period').order_by('period').all()
        
        # Cost per period
        cost_per_period = self.db.query(
            date_trunc.label('period'),
            func.sum(Call.cost).label('cost')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by('period').order_by('period').all()
        
        # Format results
        trends = []
        for i, (period, count) in enumerate(calls_per_period):
            success_data = success_per_period[i] if i < len(success_per_period) else (period, 0, 0)
            cost_data = cost_per_period[i] if i < len(cost_per_period) else (period, 0)
            
            success_rate = (success_data[1] / success_data[2] * 100) if success_data[2] > 0 else 0
            
            trends.append({
                "period": str(period),
                "total_calls": count,
                "success_rate": round(success_rate, 2),
                "total_cost": round(float(cost_data[1] or 0), 2)
            })
        
        return {
            "group_by": group_by,
            "days": days,
            "data": trends
        }
    
    # ========================================================================
    # AGENT PERFORMANCE
    # ========================================================================
    
    def get_agent_performance(self, agent_id: int, days: int = 30) -> Dict:
        """
        Get performance metrics for a specific agent
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        agent = self.db.query(Agent).filter(
            Agent.id == agent_id,
            Agent.user_id == self.user_id
        ).first()
        
        if not agent:
            return {}
        
        calls = self.db.query(Call).filter(
            Call.agent_id == agent_id,
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).all()
        
        total_calls = len(calls)
        completed_calls = len([c for c in calls if c.status == CallStatus.COMPLETED])
        failed_calls = len([c for c in calls if c.status in [CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER]])
        
        # Calculate metrics
        success_rate = (completed_calls / total_calls * 100) if total_calls > 0 else 0
        
        durations = [c.duration_seconds for c in calls if c.duration_seconds]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        costs = [c.cost for c in calls if c.cost]
        total_cost = sum(costs)
        avg_cost = total_cost / len(costs) if costs else 0
        
        # Sentiment analysis
        positive_calls = len([c for c in calls if c.sentiment == "positive"])
        sentiment_score = (positive_calls / total_calls * 100) if total_calls > 0 else 0
        
        # Quality scores
        quality_scores = [c.quality_score for c in calls if c.quality_score]
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        return {
            "agent_id": agent_id,
            "agent_name": agent.name,
            "period_days": days,
            "total_calls": total_calls,
            "completed_calls": completed_calls,
            "failed_calls": failed_calls,
            "success_rate": round(success_rate, 2),
            "avg_duration_seconds": round(avg_duration, 2),
            "total_duration_hours": round(sum(durations) / 3600, 2) if durations else 0,
            "total_cost": round(total_cost, 2),
            "avg_cost_per_call": round(avg_cost, 2),
            "sentiment_score": round(sentiment_score, 2),
            "avg_quality_score": round(avg_quality, 2)
        }
    
    # ========================================================================
    # AGENT COMPARISON
    # ========================================================================
    
    def compare_agents(self, agent_ids: List[int], days: int = 30) -> List[Dict]:
        """
        Compare performance of multiple agents
        """
        comparison = []
        
        for agent_id in agent_ids:
            performance = self.get_agent_performance(agent_id, days)
            if performance:
                comparison.append(performance)
        
        return comparison
    
    # ========================================================================
    # COST ANALYTICS
    # ========================================================================
    
    def get_cost_breakdown(self, days: int = 30) -> Dict:
        """
        Get detailed cost breakdown
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Total cost
        total_cost = self.db.query(func.sum(Call.cost)).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).scalar() or 0
        
        # Cost by agent
        cost_by_agent = self.db.query(
            Agent.id,
            Agent.name,
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls')
        ).join(Call, Call.agent_id == Agent.id).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by(Agent.id, Agent.name).all()
        
        # Cost by call type
        cost_by_type = self.db.query(
            Call.call_type,
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by(Call.call_type).all()
        
        # Cost by status
        cost_by_status = self.db.query(
            Call.status,
            func.sum(Call.cost).label('cost'),
            func.count(Call.id).label('calls')
        ).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date
        ).group_by(Call.status).all()
        
        return {
            "period_days": days,
            "total_cost": round(float(total_cost), 2),
            "by_agent": [
                {
                    "agent_id": agent_id,
                    "agent_name": name,
                    "cost": round(float(cost), 2),
                    "calls": calls,
                    "avg_cost": round(float(cost) / calls, 2) if calls > 0 else 0
                }
                for agent_id, name, cost, calls in cost_by_agent
            ],
            "by_call_type": [
                {
                    "call_type": call_type.value,
                    "cost": round(float(cost), 2),
                    "calls": calls
                }
                for call_type, cost, calls in cost_by_type
            ],
            "by_status": [
                {
                    "status": status.value,
                    "cost": round(float(cost), 2),
                    "calls": calls
                }
                for status, cost, calls in cost_by_status
            ]
        }
    
    # ========================================================================
    # CAMPAIGN ANALYTICS
    # ========================================================================
    
    def get_campaign_analytics(self, days: int = 30) -> Dict:
        """
        Get analytics for campaigns
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        campaigns = self.db.query(Campaign).filter(
            Campaign.user_id == self.user_id,
            Campaign.created_at >= start_date
        ).all()
        
        total_campaigns = len(campaigns)
        active_campaigns = len([c for c in campaigns if c.status == CampaignStatus.RUNNING])
        completed_campaigns = len([c for c in campaigns if c.status == CampaignStatus.COMPLETED])
        
        total_contacts = sum(c.total_contacts for c in campaigns)
        total_completed = sum(c.completed_calls for c in campaigns)
        total_failed = sum(c.failed_calls for c in campaigns)
        
        success_rate = (total_completed / (total_completed + total_failed) * 100) if (total_completed + total_failed) > 0 else 0
        
        total_cost = sum(c.total_cost for c in campaigns)
        
        return {
            "period_days": days,
            "total_campaigns": total_campaigns,
            "active_campaigns": active_campaigns,
            "completed_campaigns": completed_campaigns,
            "total_contacts": total_contacts,
            "total_completed_calls": total_completed,
            "total_failed_calls": total_failed,
            "success_rate": round(success_rate, 2),
            "total_cost": round(total_cost, 2),
            "avg_cost_per_campaign": round(total_cost / total_campaigns, 2) if total_campaigns > 0 else 0
        }