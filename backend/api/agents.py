"""
Agent Management API endpoints
APIs 19-24: Agent CRUD operations with enhanced features
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from models.agent import Agent
from models.call import Call
from models.user import User
from services.omnidim_service import omnidim_service
from utils.database import get_db
from utils.dependencies import get_current_user
from omnidimension import APIError

router = APIRouter(prefix="/api/agents", tags=["Agents"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class AgentResponse(BaseModel):
    id: int
    omnidim_agent_id: str
    name: str
    description: Optional[str]
    total_calls: int
    total_duration_seconds: int
    total_cost: float
    success_rate: float
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    agents: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int


class AgentCreate(BaseModel):
    name: str
    welcome_message: str
    context_breakdown: List[Dict[str, Any]]
    description: Optional[str] = None
    call_type: Optional[str] = None
    transcriber: Optional[Dict[str, Any]] = None
    model: Optional[Dict[str, Any]] = None
    voice: Optional[Dict[str, Any]] = None
    web_search: Optional[Dict[str, Any]] = None
    post_call_actions: Optional[Dict[str, Any]] = None
    filler: Optional[Dict[str, Any]] = None


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    welcome_message: Optional[str] = None
    context_breakdown: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    transcriber: Optional[Dict[str, Any]] = None
    model: Optional[Dict[str, Any]] = None
    voice: Optional[Dict[str, Any]] = None
    web_search: Optional[Dict[str, Any]] = None
    post_call_actions: Optional[Dict[str, Any]] = None
    filler: Optional[Dict[str, Any]] = None


class AgentStatsResponse(BaseModel):
    agent_id: int
    omnidim_agent_id: str
    name: str
    total_calls: int
    completed_calls: int
    failed_calls: int
    total_duration_seconds: int
    avg_duration_seconds: float
    total_cost: float
    avg_cost: float
    success_rate: float
    recent_calls: List[Dict[str, Any]]


# ============================================================================
# API 19: GET /api/agents/list - List Agents
# ============================================================================

@router.get("/list", response_model=AgentListResponse)
def list_agents(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all agents for the current user
    """
    try:
        # Get user's agents from database
        offset = (page - 1) * page_size
        user_agents = db.query(Agent).filter(
            Agent.user_id == current_user.id
        ).offset(offset).limit(page_size).all()
        
        total = db.query(Agent).filter(Agent.user_id == current_user.id).count()
        
        # Convert to dict format
        agents_list = []
        for agent in user_agents:
            agents_list.append({
                "id": agent.id,
                "omnidim_agent_id": agent.omnidim_agent_id,
                "name": agent.name,
                "description": agent.description,
                "total_calls": agent.total_calls,
                "total_duration_seconds": agent.total_duration_seconds,
                "total_cost": agent.total_cost,
                "success_rate": agent.success_rate,
                "created_at": agent.created_at,
                "updated_at": agent.updated_at
            })
        
        return {
            "agents": agents_list,
            "total": total,
            "page": page,
            "page_size": page_size
        }
        
    except Exception as e:
        print("❌ Error listing agents:", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing agents: {str(e)}"
        )


# ============================================================================
# API 20: GET /api/agents/{agent_id} - Get Agent Details
# ============================================================================

@router.get("/{agent_id}")
def get_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific agent
    
    Combines OmniDimension data with your database statistics
    """
    try:
        # Fetch from OmniDimension
        omnidim_agent = omnidim_service.get_agent(agent_id)
        
        # Get from database
        db_agent = db.query(Agent).filter(
            Agent.omnidim_agent_id == agent_id,
            Agent.user_id == current_user.id
        ).first()
        
        # Combine data
        response = {
            **omnidim_agent,
            "total_calls": db_agent.total_calls if db_agent else 0,
            "total_duration_seconds": db_agent.total_duration_seconds if db_agent else 0,
            "total_cost": db_agent.total_cost if db_agent else 0.0,
            "success_rate": db_agent.success_rate if db_agent else 0.0,
            "db_id": db_agent.id if db_agent else None,
            "created_at": db_agent.created_at if db_agent else None
        }
        
        return response
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching agent: {str(e)}"
        )


# ============================================================================
# API 21: POST /api/agents/create - Create Agent
# ============================================================================

@router.post("/")
async def create_agent(
    agent_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new agent"""
    try:
        print(f"📝 Creating agent with data: {agent_data}")
        
        # Validate context_breakdown format
        context_breakdown = agent_data.get('context_breakdown', [])
        if not isinstance(context_breakdown, list):
            raise HTTPException(
                status_code=400, 
                detail="context_breakdown must be a list"
            )
        
        # Ensure each item has title and body
        for item in context_breakdown:
            if not isinstance(item, dict) or 'title' not in item or 'body' not in item:
                raise HTTPException(
                    status_code=400,
                    detail="Each context_breakdown item must have 'title' and 'body'"
                )
        
        # Create agent in OmniDimension
        omnidim_response = omnidim_service.create_agent(agent_data)
        
        if not omnidim_response or 'agent_id' not in omnidim_response:
            raise HTTPException(
                status_code=500, 
                detail="Failed to create agent in OmniDimension"
            )
        
        # Create agent in database
        new_agent = Agent(
            name=agent_data.get('name'),
            description=agent_data.get('description', ''),
            omnidim_agent_id=str(omnidim_response['agent_id']),
            user_id=current_user.id,
            welcome_message=agent_data.get('welcome_message'),
            system_prompt=agent_data.get('context_breakdown', [{}])[0].get('body', ''),
            voice_id=agent_data.get('voice', {}).get('voice_id'),
            model_id=agent_data.get('model', {}).get('model_id'),
        )
        
        db.add(new_agent)
        db.commit()
        db.refresh(new_agent)
        
        print(f"✅ Agent created successfully: {new_agent.id}")
        
        return {
            "id": new_agent.id,
            "db_id": new_agent.id,
            "omnidim_agent_id": new_agent.omnidim_agent_id,
            "name": new_agent.name,
            "description": new_agent.description,
            "message": "Agent created successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error creating agent: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=500, 
            detail=f"Error creating agent: {str(e)}"
        )


# ============================================================================
# API 22: PUT /api/agents/{agent_id} - Update Agent
# ============================================================================

@router.put("/{agent_id}")
def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update agent configuration
    """
    try:
        # Check if user owns this agent
        db_agent = db.query(Agent).filter(
            Agent.omnidim_agent_id == agent_id,
            Agent.user_id == current_user.id
        ).first()
        
        if not db_agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found or you don't have permission"
            )
        
        # Update in OmniDimension
        update_data = agent_data.model_dump(exclude={'description'}, exclude_none=True)
        omnidim_response = omnidim_service.update_agent(agent_id, update_data)
        
        # Update in database
        if agent_data.name:
            db_agent.name = agent_data.name
        if agent_data.description is not None:
            db_agent.description = agent_data.description
        
        db.commit()
        
        return {
            **omnidim_response,
            "message": "Agent updated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating agent: {str(e)}"
        )


# ============================================================================
# API 23: DELETE /api/agents/{agent_id} - Delete Agent
# ============================================================================

@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an agent"""
    try:
        # Get agent
        agent = db.query(Agent).filter(
            Agent.id == agent_id,
            Agent.user_id == current_user.id
        ).first()
        
        if not agent:
            raise HTTPException(
                status_code=404,
                detail="Agent not found"
            )
        
        # Try to delete from OmniDimension if it has a valid ID
        if agent.omnidim_agent_id and agent.omnidim_agent_id != 'None':
            try:
                omnidim_agent_id = int(agent.omnidim_agent_id)
                omnidim_service.delete_agent(omnidim_agent_id)
                print(f"✅ Deleted agent from OmniDimension: {omnidim_agent_id}")
            except (ValueError, Exception) as e:
                print(f"⚠️ Failed to delete from OmniDimension (continuing anyway): {e}")
        
        # Delete from our database
        db.delete(agent)
        db.commit()
        
        return {"message": "Agent deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error deleting agent: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete agent: {str(e)}"
        )


# ============================================================================
# API 24: GET /api/agents/{agent_id}/stats - Get Agent Statistics
# ============================================================================

@router.get("/{agent_id}/stats", response_model=AgentStatsResponse)
def get_agent_stats(
    agent_id: str,
    limit: int = Query(10, ge=1, le=50, description="Number of recent calls to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed statistics for an agent
    
    - Total calls, duration, cost
    - Success rate
    - Recent calls
    """
    # Check if user owns this agent
    db_agent = db.query(Agent).filter(
        Agent.omnidim_agent_id == agent_id,
        Agent.user_id == current_user.id
    ).first()
    
    if not db_agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found or you don't have permission"
        )
    
    # Get call statistics
    calls = db.query(Call).filter(Call.agent_id == db_agent.id).all()
    
    completed_calls = len([c for c in calls if c.status.value == "completed"])
    failed_calls = len([c for c in calls if c.status.value in ["failed", "busy", "no_answer"]])
    
    total_duration = sum([c.duration_seconds for c in calls if c.duration_seconds])
    avg_duration = total_duration / len(calls) if calls else 0
    
    total_cost = sum([c.cost for c in calls if c.cost])
    avg_cost = total_cost / len(calls) if calls else 0
    
    success_rate = (completed_calls / len(calls) * 100) if calls else 0
    
    # Get recent calls
    recent_calls = db.query(Call).filter(Call.agent_id == db_agent.id)\
        .order_by(Call.created_at.desc())\
        .limit(limit)\
        .all()
    
    recent_calls_data = [
        {
            "id": call.id,
            "omnidim_call_id": call.omnidim_call_id,
            "to_number": call.to_number,
            "status": call.status.value,
            "duration_seconds": call.duration_seconds,
            "cost": call.cost,
            "created_at": call.created_at
        }
        for call in recent_calls
    ]
    
    return {
        "agent_id": db_agent.id,
        "omnidim_agent_id": db_agent.omnidim_agent_id,
        "name": db_agent.name,
        "total_calls": len(calls),
        "completed_calls": completed_calls,
        "failed_calls": failed_calls,
        "total_duration_seconds": total_duration,
        "avg_duration_seconds": avg_duration,
        "total_cost": total_cost,
        "avg_cost": avg_cost,
        "success_rate": success_rate,
        "recent_calls": recent_calls_data
    }

# ============================================================================
# API: GET /api/agents/voices - Get Available Voices
# ============================================================================

@router.get("/voices")
async def get_voices():
    """
    Get list of available voices from OmniDimension
    No authentication required for this endpoint
    """
    try:
        voices = omnidim_service.get_voices()
        return voices
    except Exception as e:
        print(f"❌ Error fetching voices: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch voices: {str(e)}"
        )


# ============================================================================
# API: GET /api/agents/models - Get Available Models
# ============================================================================

@router.get("/models")
async def get_models():
    """
    Get list of available AI models from OmniDimension
    No authentication required for this endpoint
    """
    try:
        models = omnidim_service.get_models()
        return models
    except Exception as e:
        print(f"❌ Error fetching models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch models: {str(e)}"
        )