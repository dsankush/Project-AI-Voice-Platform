"""
Bulk Call Campaign Management API endpoints
APIs 37-44: Campaign CRUD, control, and monitoring
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from models.campaign import Campaign, CampaignStatus
from models.agent import Agent
from models.user import User
from services.omnidim_service import omnidim_service
from utils.database import get_db
from utils.dependencies import get_current_user
import csv
import io

router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    agent_id: str  # OmniDimension agent ID
    phone_number_id: int
    contact_list: List[Dict[str, Any]]
    is_scheduled: bool = False
    scheduled_at: Optional[datetime] = None
    timezone: str = "UTC"
    concurrent_limit: int = 100


class CampaignResponse(BaseModel):
    id: int
    omnidim_campaign_id: Optional[str]
    name: str
    description: Optional[str]
    status: CampaignStatus
    agent_id: int
    total_contacts: int
    completed_calls: int
    failed_calls: int
    pending_calls: int
    total_cost: float
    success_rate: float
    is_scheduled: bool
    scheduled_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class CampaignListResponse(BaseModel):
    campaigns: List[CampaignResponse]
    total: int
    page: int
    page_size: int


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    timezone: Optional[str] = None


class CampaignAction(BaseModel):
    action: str  # pause, resume, stop


class CampaignReschedule(BaseModel):
    new_scheduled_datetime: datetime
    new_timezone: str = "UTC"


class CampaignProgressResponse(BaseModel):
    campaign_id: int
    name: str
    status: CampaignStatus
    progress_percentage: float
    total_contacts: int
    completed_calls: int
    failed_calls: int
    in_progress_calls: int
    pending_calls: int
    estimated_completion_time: Optional[datetime]
    started_at: Optional[datetime]
    elapsed_time_seconds: Optional[int]


# ============================================================================
# API 37: POST /api/campaigns/create - Create Bulk Campaign
# ============================================================================

@router.post("/create", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create_campaign(
    campaign_data: CampaignCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a bulk call campaign
    
    - Creates campaign in OmniDimension
    - Stores campaign metadata in database
    - Returns campaign details
    """
    try:
        # Verify agent belongs to user
        db_agent = db.query(Agent).filter(
            Agent.omnidim_agent_id == campaign_data.agent_id,
            Agent.user_id == current_user.id
        ).first()
        
        if not db_agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found or you don't have permission"
            )
        
        # Validate contact list
        if not campaign_data.contact_list or len(campaign_data.contact_list) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contact list cannot be empty"
            )
        
        # Create campaign in OmniDimension
        omnidim_params = {
            "name": campaign_data.name,
            "contact_list": campaign_data.contact_list,
            "phone_number_id": campaign_data.phone_number_id,
            "agent_id": int(campaign_data.agent_id)
        }
        
        if campaign_data.is_scheduled:
            omnidim_params["is_scheduled"] = True
            omnidim_params["scheduled_datetime"] = campaign_data.scheduled_at.strftime("%Y-%m-%d %H:%M:%S")
            omnidim_params["timezone"] = campaign_data.timezone
        
        omnidim_response = omnidim_service.create_bulk_calls(**omnidim_params)
        
        # Store campaign in database
        new_campaign = Campaign(
            omnidim_campaign_id=str(omnidim_response.get('id') or omnidim_response.get('campaign_id')),
            user_id=current_user.id,
            agent_id=db_agent.id,
            name=campaign_data.name,
            description=campaign_data.description,
            status=CampaignStatus.SCHEDULED if campaign_data.is_scheduled else CampaignStatus.RUNNING,
            is_scheduled=campaign_data.is_scheduled,
            scheduled_at=campaign_data.scheduled_at,
            timezone=campaign_data.timezone,
            total_contacts=len(campaign_data.contact_list),
            completed_calls=0,
            failed_calls=0,
            pending_calls=len(campaign_data.contact_list),
            total_cost=0.0,
            success_rate=0.0
        )
        
        if not campaign_data.is_scheduled:
            new_campaign.started_at = datetime.utcnow()
        
        db.add(new_campaign)
        db.commit()
        db.refresh(new_campaign)
        
        return new_campaign
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating campaign: {str(e)}"
        )


# ============================================================================
# API 38: GET /api/campaigns/list - List Campaigns
# ============================================================================

@router.get("/list", response_model=CampaignListResponse)
def list_campaigns(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    status: Optional[CampaignStatus] = None,
    agent_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all campaigns with filters
    
    Filters:
    - status: Filter by campaign status
    - agent_id: Filter by agent
    """
    query = db.query(Campaign).filter(Campaign.user_id == current_user.id)
    
    # Apply filters
    if status:
        query = query.filter(Campaign.status == status)
    
    if agent_id:
        query = query.filter(Campaign.agent_id == agent_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination and ordering
    offset = (page - 1) * page_size
    campaigns = query.order_by(desc(Campaign.created_at)).offset(offset).limit(page_size).all()
    
    return {
        "campaigns": campaigns,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 39: GET /api/campaigns/{campaign_id} - Get Campaign Details
# ============================================================================

@router.get("/{campaign_id}")
def get_campaign(
    campaign_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific campaign
    
    Combines database data with OmniDimension campaign details
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Try to get additional details from OmniDimension
    try:
        if campaign.omnidim_campaign_id:
            omnidim_campaign = omnidim_service.detail_bulk_calls(int(campaign.omnidim_campaign_id))
            
            # Update database with latest data
            if omnidim_campaign.get('completed_calls') is not None:
                campaign.completed_calls = omnidim_campaign['completed_calls']
            if omnidim_campaign.get('failed_calls') is not None:
                campaign.failed_calls = omnidim_campaign['failed_calls']
            if omnidim_campaign.get('pending_calls') is not None:
                campaign.pending_calls = omnidim_campaign['pending_calls']
            
            db.commit()
            
            return {
                **campaign.__dict__,
                "omnidim_data": omnidim_campaign
            }
    except Exception as e:
        # Return database data even if OmniDimension fails
        pass
    
    return campaign


# ============================================================================
# API 40: PUT /api/campaigns/{campaign_id} - Update Campaign
# ============================================================================

@router.put("/{campaign_id}", response_model=CampaignResponse)
def update_campaign(
    campaign_id: int,
    campaign_data: CampaignUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update campaign details
    
    Note: Can only update campaigns that haven't started yet
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Check if campaign can be updated
    if campaign.status not in [CampaignStatus.DRAFT, CampaignStatus.SCHEDULED, CampaignStatus.PAUSED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot update campaign with status: {campaign.status.value}"
        )
    
    # Update fields
    update_data = campaign_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(campaign, key, value)
    
    db.commit()
    db.refresh(campaign)
    
    return campaign


# ============================================================================
# API 41: DELETE /api/campaigns/{campaign_id} - Delete Campaign
# ============================================================================

@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a campaign
    
    Note: Can only delete campaigns that haven't started or are completed
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Check if campaign can be deleted
    if campaign.status == CampaignStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete running campaign. Please stop it first."
        )
    
    # Cancel in OmniDimension if exists
    try:
        if campaign.omnidim_campaign_id:
            omnidim_service.cancel_bulk_calls(int(campaign.omnidim_campaign_id))
    except Exception:
        pass  # Continue even if OmniDimension cancel fails
    
    db.delete(campaign)
    db.commit()
    
    return {
        "message": "Campaign deleted successfully",
        "campaign_id": campaign_id
    }


# ============================================================================
# API 42: POST /api/campaigns/{campaign_id}/actions - Campaign Control
# ============================================================================

@router.post("/{campaign_id}/actions")
def campaign_actions(
    campaign_id: int,
    action_data: CampaignAction,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Control campaign (pause, resume, stop)
    
    Actions:
    - pause: Temporarily stop the campaign
    - resume: Resume a paused campaign
    - stop: Permanently stop the campaign
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Validate action
    valid_actions = ['pause', 'resume', 'stop']
    if action_data.action not in valid_actions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid action. Must be one of: {', '.join(valid_actions)}"
        )
    
    # Execute action in OmniDimension
    try:
        if campaign.omnidim_campaign_id:
            omnidim_service.bulk_calls_actions(
                bulk_call_id=int(campaign.omnidim_campaign_id),
                action=action_data.action
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error executing action in OmniDimension: {str(e)}"
        )
    
    # Update campaign status in database
    if action_data.action == 'pause':
        if campaign.status != CampaignStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only pause running campaigns"
            )
        campaign.status = CampaignStatus.PAUSED
    
    elif action_data.action == 'resume':
        if campaign.status != CampaignStatus.PAUSED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only resume paused campaigns"
            )
        campaign.status = CampaignStatus.RUNNING
    
    elif action_data.action == 'stop':
        if campaign.status in [CampaignStatus.COMPLETED, CampaignStatus.CANCELLED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Campaign already stopped"
            )
        campaign.status = CampaignStatus.CANCELLED
        campaign.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(campaign)
    
    return {
        "message": f"Campaign {action_data.action} successful",
        "campaign_id": campaign_id,
        "action": action_data.action,
        "new_status": campaign.status.value
    }


# ============================================================================
# API 43: GET /api/campaigns/{campaign_id}/progress - Real-time Progress
# ============================================================================

@router.get("/{campaign_id}/progress", response_model=CampaignProgressResponse)
def get_campaign_progress(
    campaign_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get real-time progress of a campaign
    
    Returns:
    - Progress percentage
    - Call statistics
    - Estimated completion time
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Try to get latest data from OmniDimension
    try:
        if campaign.omnidim_campaign_id:
            omnidim_campaign = omnidim_service.detail_bulk_calls(int(campaign.omnidim_campaign_id))
            
            # Update database with latest data
            campaign.completed_calls = omnidim_campaign.get('completed_calls', campaign.completed_calls)
            campaign.failed_calls = omnidim_campaign.get('failed_calls', campaign.failed_calls)
            campaign.pending_calls = omnidim_campaign.get('pending_calls', campaign.pending_calls)
            
            db.commit()
    except Exception:
        pass  # Use database data if OmniDimension fails
    
    # Calculate progress
    total_processed = campaign.completed_calls + campaign.failed_calls
    progress_percentage = (total_processed / campaign.total_contacts * 100) if campaign.total_contacts > 0 else 0
    
    # Calculate in-progress calls
    in_progress_calls = campaign.total_contacts - total_processed - campaign.pending_calls
    
    # Estimate completion time
    estimated_completion = None
    elapsed_time_seconds = None
    
    if campaign.started_at and campaign.status == CampaignStatus.RUNNING:
        elapsed_time_seconds = int((datetime.utcnow() - campaign.started_at).total_seconds())
        
        if total_processed > 0:
            avg_time_per_call = elapsed_time_seconds / total_processed
            remaining_calls = campaign.pending_calls + in_progress_calls
            remaining_seconds = avg_time_per_call * remaining_calls
            estimated_completion = datetime.utcnow() + timedelta(seconds=remaining_seconds)
    
    return {
        "campaign_id": campaign.id,
        "name": campaign.name,
        "status": campaign.status,
        "progress_percentage": round(progress_percentage, 2),
        "total_contacts": campaign.total_contacts,
        "completed_calls": campaign.completed_calls,
        "failed_calls": campaign.failed_calls,
        "in_progress_calls": in_progress_calls,
        "pending_calls": campaign.pending_calls,
        "estimated_completion_time": estimated_completion,
        "started_at": campaign.started_at,
        "elapsed_time_seconds": elapsed_time_seconds
    }


# ============================================================================
# API 44: POST /api/campaigns/{campaign_id}/reschedule - Reschedule Campaign
# ============================================================================

@router.post("/{campaign_id}/reschedule")
def reschedule_campaign(
    campaign_id: int,
    reschedule_data: CampaignReschedule,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reschedule a campaign to a new date and time
    
    Can only reschedule scheduled or paused campaigns
    """
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Check if campaign can be rescheduled
    if campaign.status not in [CampaignStatus.SCHEDULED, CampaignStatus.PAUSED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reschedule campaign with status: {campaign.status.value}"
        )
    
    # Validate new scheduled time is in the future
    if reschedule_data.new_scheduled_datetime <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New scheduled time must be in the future"
        )
    
    # Reschedule in OmniDimension
    try:
        if campaign.omnidim_campaign_id:
            omnidim_service.bulk_calls_actions(
                bulk_call_id=int(campaign.omnidim_campaign_id),
                action="reschedule",
                new_scheduled_datetime=reschedule_data.new_scheduled_datetime.strftime("%Y-%m-%d %H:%M:%S"),
                new_timezone=reschedule_data.new_timezone
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error rescheduling in OmniDimension: {str(e)}"
        )
    
    # Update campaign in database
    campaign.scheduled_at = reschedule_data.new_scheduled_datetime
    campaign.timezone = reschedule_data.new_timezone
    campaign.status = CampaignStatus.SCHEDULED
    campaign.is_scheduled = True
    
    db.commit()
    db.refresh(campaign)
    
    return {
        "message": "Campaign rescheduled successfully",
        "campaign_id": campaign_id,
        "new_scheduled_at": campaign.scheduled_at,
        "timezone": campaign.timezone,
        "status": campaign.status.value
    }


# ============================================================================
# BONUS API: POST /api/campaigns/upload-csv - Upload CSV Contact List
# ============================================================================

@router.post("/upload-csv")
async def upload_csv_contacts(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a CSV file with contact list
    
    Returns parsed contact list ready for campaign creation
    
    CSV Format:
    phone_number,name,company,custom_field1,custom_field2,...
    """
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV"
        )
    
    try:
        # Read file content
        contents = await file.read()
        csv_content = contents.decode('utf-8')
        
        # Parse CSV
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        contact_list = []
        
        for row in csv_reader:
            # Validate phone number exists
            if 'phone_number' not in row or not row['phone_number']:
                continue
            
            contact_list.append(dict(row))
        
        if len(contact_list) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid contacts found in CSV. Ensure 'phone_number' column exists."
            )
        
        return {
            "message": "CSV parsed successfully",
            "total_contacts": len(contact_list),
            "contact_list": contact_list,
            "columns": list(contact_list[0].keys()) if contact_list else []
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error parsing CSV: {str(e)}"
        )