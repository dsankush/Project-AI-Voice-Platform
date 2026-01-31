"""
Call Management API endpoints
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from models.call import Call, CallStatus, CallType
from models.agent import Agent
from models.user import User
from services.omnidim_service import omnidim_service
from utils.database import get_db
from utils.dependencies import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/calls", tags=["Calls"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class CallDispatchRequest(BaseModel):
    agent_id: int
    to_number: str = Field(..., description="Phone number to call (E.164 format)")
    from_number: Optional[str] = Field(None, description="Caller ID (optional)")
    variables: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom variables")


class CallResponse(BaseModel):
    id: int
    omnidim_call_id: Optional[str]
    agent_id: int
    agent_name: str
    to_number: str
    from_number: Optional[str]
    status: str
    duration_seconds: int
    cost: float
    recording_url: Optional[str]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class CallListResponse(BaseModel):
    calls: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int


# ============================================================================
# API: POST /api/calls/dispatch - Dispatch Call
# ============================================================================

@router.post("/dispatch", status_code=status.HTTP_201_CREATED)
async def dispatch_call(
    call_request: CallDispatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Dispatch a new outbound call
    """
    try:
        logger.info(f"📞 Dispatching call for user {current_user.id} to {call_request.to_number}")
        
        # Validate agent belongs to user
        agent = db.query(Agent).filter(
            Agent.id == call_request.agent_id,
            Agent.user_id == current_user.id
        ).first()
        
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found or you don't have permission"
            )
        
        if not agent.omnidim_agent_id or agent.omnidim_agent_id == 'None':
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Agent is not properly configured. Please recreate the agent."
            )
        
        # Dispatch call via OmniDimension
        logger.info(f"📤 Calling OmniDimension API - Agent: {agent.omnidim_agent_id}, To: {call_request.to_number}")
        
        omnidim_response = omnidim_service.dispatch_call(
            agent_id=int(agent.omnidim_agent_id),
            to_number=call_request.to_number,
            from_number_id=None,
            call_context=call_request.variables or {}
        )
        
        logger.info(f"✅ OmniDimension response: {omnidim_response}")
        
        # Extract call ID from response
        omnidim_call_id = None
        if omnidim_response:
            if isinstance(omnidim_response, dict):
                omnidim_call_id = omnidim_response.get('call_id') or omnidim_response.get('id') or omnidim_response.get('request_id')
            
        # Create call record in database
        new_call = Call(
            omnidim_call_id=str(omnidim_call_id) if omnidim_call_id else None,
            agent_id=agent.id,
            user_id=current_user.id,
            call_type=CallType.OUTBOUND,
            to_number=call_request.to_number,
            from_number=call_request.from_number,
            status=CallStatus.QUEUED,
            variables=json.dumps(call_request.variables) if call_request.variables else None,
            duration_seconds=0,
            cost=0.0
        )
        
        db.add(new_call)
        db.commit()
        db.refresh(new_call)
        
        logger.info(f"✅ Call created in database with ID: {new_call.id}")
        
        return {
            "id": new_call.id,
            "omnidim_call_id": new_call.omnidim_call_id,
            "agent_id": new_call.agent_id,
            "agent_name": agent.name,
            "to_number": new_call.to_number,
            "from_number": new_call.from_number,
            "status": new_call.status.value,
            "created_at": new_call.created_at,
            "message": "Call dispatched successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error dispatching call: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error dispatching call: {str(e)}"
        )


# ============================================================================
# API: GET /api/calls/ - List Calls
# ============================================================================

@router.get("/", response_model=CallListResponse)
async def list_calls(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    agent_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all calls for the current user with filtering and pagination
    """
    try:
        logger.info(f"📋 Listing calls for user {current_user.id} - Page: {page}, Size: {page_size}")
        
        # Build query
        query = db.query(Call).filter(Call.user_id == current_user.id)
        
        # Apply filters
        if agent_id:
            query = query.filter(Call.agent_id == agent_id)
            logger.info(f"  Filter: agent_id={agent_id}")
        
        if status_filter:
            try:
                # Convert string to CallStatus enum
                status_enum = CallStatus(status_filter)
                query = query.filter(Call.status == status_enum)
                logger.info(f"  Filter: status={status_filter}")
            except ValueError:
                logger.warning(f"  Invalid status filter: {status_filter}")
        
        # Get total count
        total = query.count()
        logger.info(f"  Total calls found: {total}")
        
        # Apply pagination
        offset = (page - 1) * page_size
        calls = query.order_by(desc(Call.created_at)).offset(offset).limit(page_size).all()
        
        # Format response
        calls_data = []
        for call in calls:
            agent = db.query(Agent).filter(Agent.id == call.agent_id).first()
            calls_data.append({
                "id": call.id,
                "omnidim_call_id": call.omnidim_call_id,
                "agent_id": call.agent_id,
                "agent_name": agent.name if agent else "Unknown",
                "to_number": call.to_number,
                "from_number": call.from_number,
                "status": call.status.value if hasattr(call.status, 'value') else str(call.status),
                "duration_seconds": call.duration_seconds or 0,
                "cost": float(call.cost) if call.cost else 0.0,
                "recording_url": call.recording_url,
                "started_at": call.started_at.isoformat() if call.started_at else None,
                "ended_at": call.ended_at.isoformat() if call.ended_at else None,
                "created_at": call.created_at.isoformat() if call.created_at else None
            })
        
        logger.info(f"✅ Returning {len(calls_data)} calls")
        
        return {
            "calls": calls_data,
            "total": total,
            "page": page,
            "page_size": page_size
        }
        
    except Exception as e:
        logger.error(f"❌ Error listing calls: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing calls: {str(e)}"
        )


# ============================================================================
# API: GET /api/calls/{call_id} - Get Call Details
# ============================================================================

@router.get("/{call_id}")
async def get_call(
    call_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific call
    """
    try:
        logger.info(f"📞 Getting call details for call_id={call_id}, user={current_user.id}")
        
        # Get call from database
        call = db.query(Call).filter(
            Call.id == call_id,
            Call.user_id == current_user.id
        ).first()
        
        if not call:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Call not found"
            )
        
        # Get agent info
        agent = db.query(Agent).filter(Agent.id == call.agent_id).first()
        
        # Parse variables back to dict
        variables = None
        if call.variables:
            try:
                variables = json.loads(call.variables)
            except:
                variables = {}
        
        response = {
            "id": call.id,
            "omnidim_call_id": call.omnidim_call_id,
            "agent_id": call.agent_id,
            "agent_name": agent.name if agent else "Unknown",
            "to_number": call.to_number,
            "from_number": call.from_number,
            "status": call.status.value if hasattr(call.status, 'value') else str(call.status),
            "duration_seconds": call.duration_seconds or 0,
            "cost": float(call.cost) if call.cost else 0.0,
            "recording_url": call.recording_url,
            "transcription": call.transcription,
            "sentiment": call.sentiment,
            "variables": variables,
            "started_at": call.started_at.isoformat() if call.started_at else None,
            "ended_at": call.ended_at.isoformat() if call.ended_at else None,
            "created_at": call.created_at.isoformat() if call.created_at else None
        }
        
        logger.info(f"✅ Call details retrieved successfully")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching call: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching call: {str(e)}"
        )