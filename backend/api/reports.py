"""
Report Generation API endpoints
APIs 75-81: Generate, download, and schedule reports
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
from models.user import User
from models.report import Report, ScheduledReport, ReportType, ReportFormat, ReportStatus
from services.report_service import ReportService
from services.storage_service import storage_service
from utils.database import get_db
from utils.dependencies import get_current_user
import io
import json

router = APIRouter(prefix="/api/reports", tags=["Reports"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class ReportGenerateRequest(BaseModel):
    name: str
    report_type: ReportType
    report_format: ReportFormat
    start_date: datetime
    end_date: datetime
    agent_id: Optional[int] = None
    filters: Optional[dict] = None


class ScheduledReportCreate(BaseModel):
    name: str
    report_type: ReportType
    report_format: ReportFormat
    frequency: str  # daily, weekly, monthly
    email_recipients: List[EmailStr]
    filters: Optional[dict] = None


class ScheduledReportUpdate(BaseModel):
    name: Optional[str] = None
    frequency: Optional[str] = None
    email_recipients: Optional[List[EmailStr]] = None
    is_active: Optional[bool] = None


# ============================================================================
# API 75: POST /api/reports/generate - Generate Report
# ============================================================================

@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_report(
    report_request: ReportGenerateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a report
    
    Report types:
    - calls: Detailed call logs
    - cost: Cost breakdown
    - performance: Agent performance metrics
    - campaign: Campaign analytics
    - custom: Custom report with specific filters
    
    Formats:
    - csv: Comma-separated values
    - excel: Excel spreadsheet
    - pdf: PDF document
    - json: JSON data
    """
    # Validate date range
    if report_request.end_date <= report_request.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after start date"
        )
    
    # Create report record
    new_report = Report(
        user_id=current_user.id,
        name=report_request.name,
        report_type=report_request.report_type,
        report_format=report_request.report_format,
        filters=json.dumps(report_request.model_dump(exclude={'name', 'report_type', 'report_format'})),
        status=ReportStatus.PENDING,
        expires_at=datetime.utcnow() + timedelta(days=7)  # Expire in 7 days
    )
    
    db.add(new_report)
    db.commit()
    db.refresh(new_report)
    
    # Generate report in background
    background_tasks.add_task(
        _generate_report_task,
        db,
        new_report.id,
        current_user.id,
        report_request
    )
    
    return {
        "report_id": new_report.id,
        "name": new_report.name,
        "status": new_report.status.value,
        "message": "Report generation started. Check status for completion.",
        "estimated_time": "1-5 minutes"
    }


def _generate_report_task(
    db: Session,
    report_id: int,
    user_id: int,
    report_request: ReportGenerateRequest
):
    """Background task to generate report"""
    report = db.query(Report).filter(Report.id == report_id).first()
    
    if not report:
        return
    
    try:
        # Update status
        report.status = ReportStatus.GENERATING
        db.commit()
        
        # Generate report
        report_service = ReportService(db, user_id)
        
        if report_request.report_type == ReportType.CALLS:
            content = report_service.generate_calls_report(
                start_date=report_request.start_date,
                end_date=report_request.end_date,
                format=report_request.report_format,
                agent_id=report_request.agent_id
            )
        else:
            # Other report types (simplified - can be expanded)
            content = report_service.generate_calls_report(
                start_date=report_request.start_date,
                end_date=report_request.end_date,
                format=report_request.report_format,
                agent_id=report_request.agent_id
            )
        
        # Upload to storage
        file_extension = report_request.report_format.value
        file_name = f"report_{report_id}_{datetime.utcnow().timestamp()}.{file_extension}"
        
        file_url = storage_service.upload_file(
            file_content=content,
            file_name=file_name,
            folder="reports"
        )
        
        # Update report
        report.file_url = file_url
        report.file_size_bytes = len(content)
        report.status = ReportStatus.COMPLETED
        report.completed_at = datetime.utcnow()
        
        db.commit()
    
    except Exception as e:
        report.status = ReportStatus.FAILED
        report.error_message = str(e)
        db.commit()


# ============================================================================
# API 76: GET /api/reports/list - List Reports
# ============================================================================

@router.get("/list")
def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    status: Optional[ReportStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all generated reports
    
    Filter by status if needed
    """
    query = db.query(Report).filter(Report.user_id == current_user.id)
    
    if status:
        query = query.filter(Report.status == status)
    
    total = query.count()
    
    offset = (page - 1) * page_size
    reports = query.order_by(Report.created_at.desc()).offset(offset).limit(page_size).all()
    
    return {
        "reports": [
            {
                "id": report.id,
                "name": report.name,
                "report_type": report.report_type.value,
                "report_format": report.report_format.value,
                "status": report.status.value,
                "file_size_mb": round(report.file_size_bytes / (1024 * 1024), 2) if report.file_size_bytes else None,
                "created_at": report.created_at,
                "completed_at": report.completed_at,
                "expires_at": report.expires_at
            }
            for report in reports
        ],
        "total": total,
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 77: GET /api/reports/{report_id} - Get Report Details
# ============================================================================

@router.get("/{report_id}")
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific report
    """
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return {
        "id": report.id,
        "name": report.name,
        "report_type": report.report_type.value,
        "report_format": report.report_format.value,
        "status": report.status.value,
        "file_url": report.file_url,
        "file_size_bytes": report.file_size_bytes,
        "file_size_mb": round(report.file_size_bytes / (1024 * 1024), 2) if report.file_size_bytes else None,
        "filters": json.loads(report.filters) if report.filters else None,
        "error_message": report.error_message,
        "created_at": report.created_at,
        "completed_at": report.completed_at,
        "expires_at": report.expires_at
    }


# ============================================================================
# API 78: GET /api/reports/{report_id}/download - Download Report
# ============================================================================

@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Download a generated report
    """
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    if report.status != ReportStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Report is not ready. Current status: {report.status.value}"
        )
    
    # Check if expired
    if report.expires_at and datetime.utcnow() > report.expires_at:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Report has expired"
        )
    
    try:
        # Download from storage
        content = storage_service.download_file(report.file_url)
        
        # Determine media type
        media_types = {
            ReportFormat.CSV: "text/csv",
            ReportFormat.JSON: "application/json",
            ReportFormat.EXCEL: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ReportFormat.PDF: "application/pdf"
        }
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type=media_types.get(report.report_format, "application/octet-stream"),
            headers={
                "Content-Disposition": f"attachment; filename={report.name}.{report.report_format.value}"
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error downloading report: {str(e)}"
        )


# ============================================================================
# API 79: POST /api/reports/schedule - Schedule Recurring Report
# ============================================================================

@router.post("/schedule", status_code=status.HTTP_201_CREATED)
def schedule_report(
    schedule_request: ScheduledReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Schedule a recurring report
    
    Frequency options:
    - daily: Generated every day
    - weekly: Generated every Monday
    - monthly: Generated on 1st of each month
    
    Reports are automatically generated and emailed to recipients
    """
    # Validate frequency
    valid_frequencies = ['daily', 'weekly', 'monthly']
    if schedule_request.frequency not in valid_frequencies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid frequency. Must be one of: {', '.join(valid_frequencies)}"
        )
    
    # Calculate next run time
    now = datetime.utcnow()
    if schedule_request.frequency == 'daily':
        next_run = now + timedelta(days=1)
        next_run = next_run.replace(hour=0, minute=0, second=0, microsecond=0)
    elif schedule_request.frequency == 'weekly':
        days_until_monday = (7 - now.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        next_run = now + timedelta(days=days_until_monday)
        next_run = next_run.replace(hour=0, minute=0, second=0, microsecond=0)
    else:  # monthly
        if now.day == 1:
            # If today is 1st, schedule for next month
            if now.month == 12:
                next_run = now.replace(year=now.year + 1, month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            else:
                next_run = now.replace(month=now.month + 1, day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            # Schedule for 1st of next month
            if now.month == 12:
                next_run = datetime(now.year + 1, 1, 1, 0, 0, 0)
            else:
                next_run = datetime(now.year, now.month + 1, 1, 0, 0, 0)
    
    # Create scheduled report
    new_scheduled_report = ScheduledReport(
        user_id=current_user.id,
        name=schedule_request.name,
        report_type=schedule_request.report_type,
        report_format=schedule_request.report_format,
        frequency=schedule_request.frequency,
        email_recipients=','.join(schedule_request.email_recipients),
        filters=json.dumps(schedule_request.filters) if schedule_request.filters else None,
        is_active=True,
        next_run_at=next_run
    )
    
    db.add(new_scheduled_report)
    db.commit()
    db.refresh(new_scheduled_report)
    
    return {
        "scheduled_report_id": new_scheduled_report.id,
        "name": new_scheduled_report.name,
        "frequency": new_scheduled_report.frequency,
        "next_run_at": new_scheduled_report.next_run_at,
        "recipients": schedule_request.email_recipients,
        "message": "Report scheduled successfully"
    }


# ============================================================================
# API 80: GET /api/reports/scheduled - List Scheduled Reports
# ============================================================================

@router.get("/scheduled")
def list_scheduled_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all scheduled reports
    """
    scheduled_reports = db.query(ScheduledReport).filter(
        ScheduledReport.user_id == current_user.id
    ).order_by(ScheduledReport.created_at.desc()).all()
    
    return {
        "scheduled_reports": [
            {
                "id": sr.id,
                "name": sr.name,
                "report_type": sr.report_type.value,
                "report_format": sr.report_format.value,
                "frequency": sr.frequency,
                "email_recipients": sr.email_recipients.split(','),
                "is_active": sr.is_active,
                "last_run_at": sr.last_run_at,
                "next_run_at": sr.next_run_at,
                "created_at": sr.created_at
            }
            for sr in scheduled_reports
        ],
        "total": len(scheduled_reports)
    }


# ============================================================================
# API 81: DELETE /api/reports/scheduled/{scheduled_report_id} - Delete Scheduled Report
# ============================================================================

@router.delete("/scheduled/{scheduled_report_id}")
def delete_scheduled_report(
    scheduled_report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a scheduled report
    """
    scheduled_report = db.query(ScheduledReport).filter(
        ScheduledReport.id == scheduled_report_id,
        ScheduledReport.user_id == current_user.id
    ).first()
    
    if not scheduled_report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled report not found"
        )
    
    db.delete(scheduled_report)
    db.commit()
    
    return {
        "message": "Scheduled report deleted successfully",
        "scheduled_report_id": scheduled_report_id
    }


# ============================================================================
# BONUS API: PUT /api/reports/scheduled/{scheduled_report_id} - Update Scheduled Report
# ============================================================================

@router.put("/scheduled/{scheduled_report_id}")
def update_scheduled_report(
    scheduled_report_id: int,
    update_data: ScheduledReportUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a scheduled report
    """
    scheduled_report = db.query(ScheduledReport).filter(
        ScheduledReport.id == scheduled_report_id,
        ScheduledReport.user_id == current_user.id
    ).first()
    
    if not scheduled_report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled report not found"
        )
    
    # Update fields
    if update_data.name:
        scheduled_report.name = update_data.name
    
    if update_data.frequency:
        scheduled_report.frequency = update_data.frequency
    
    if update_data.email_recipients:
        scheduled_report.email_recipients = ','.join(update_data.email_recipients)
    
    if update_data.is_active is not None:
        scheduled_report.is_active = update_data.is_active
    
    db.commit()
    db.refresh(scheduled_report)
    
    return {
        "scheduled_report_id": scheduled_report.id,
        "name": scheduled_report.name,
        "frequency": scheduled_report.frequency,
        "is_active": scheduled_report.is_active,
        "message": "Scheduled report updated successfully"
    }


@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a generated report
    """
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Delete file from storage if exists
    if report.file_url:
        try:
            storage_service.delete_file(report.file_url)
        except Exception:
            pass  # Continue even if file deletion fails
    
    db.delete(report)
    db.commit()
    
    return {
        "message": "Report deleted successfully",
        "report_id": report_id
    }