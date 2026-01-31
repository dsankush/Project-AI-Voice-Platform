"""
Recording Management API endpoints
APIs 45-54: Recording operations, downloads, transcriptions
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, func
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from models.recording import Recording
from models.call import Call
from models.user import User
from services.storage_service import storage_service
from utils.database import get_db
from utils.dependencies import get_current_user
import io
import zipfile

router = APIRouter(prefix="/api/recordings", tags=["Recordings"])


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class RecordingResponse(BaseModel):
    id: int
    call_id: int
    recording_url: str
    duration_seconds: int
    file_size_bytes: int
    file_format: str
    transcription: Optional[str]
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    keywords: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class RecordingListResponse(BaseModel):
    recordings: List[RecordingResponse]
    total: int
    page: int
    page_size: int


class RecordingSearchRequest(BaseModel):
    search_term: Optional[str] = None
    call_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    sentiment: Optional[str] = None
    min_duration: Optional[int] = None
    max_duration: Optional[int] = None


class RecordingShareRequest(BaseModel):
    expiration_hours: int = 24


class BulkDownloadRequest(BaseModel):
    recording_ids: List[int]


# ============================================================================
# API 45: GET /api/recordings/list - List Recordings
# ============================================================================

@router.get("/list", response_model=RecordingListResponse)
def list_recordings(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    call_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    sentiment: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all recordings with filters
    
    Filters:
    - call_id: Filter by specific call
    - start_date/end_date: Filter by date range
    - sentiment: Filter by sentiment (positive, neutral, negative)
    """
    query = db.query(Recording).filter(
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    )
    
    # Apply filters
    if call_id:
        query = query.filter(Recording.call_id == call_id)
    
    if start_date:
        query = query.filter(Recording.created_at >= start_date)
    
    if end_date:
        query = query.filter(Recording.created_at <= end_date)
    
    if sentiment:
        query = query.filter(Recording.sentiment.ilike(f"%{sentiment}%"))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    recordings = query.order_by(desc(Recording.created_at)).offset(offset).limit(page_size).all()
    
    return {
        "recordings": recordings,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 46: GET /api/recordings/{recording_id} - Get Recording Details
# ============================================================================

@router.get("/{recording_id}", response_model=RecordingResponse)
def get_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific recording
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    return recording


# ============================================================================
# API 47: GET /api/recordings/{recording_id}/download - Download Recording
# ============================================================================

@router.get("/{recording_id}/download")
def download_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Download a recording file
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    try:
        # Download file from storage
        file_content = storage_service.download_file(recording.recording_url)
        
        # Return as streaming response
        return StreamingResponse(
            io.BytesIO(file_content),
            media_type=f"audio/{recording.file_format}",
            headers={
                "Content-Disposition": f"attachment; filename=recording_{recording_id}.{recording.file_format}"
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error downloading recording: {str(e)}"
        )


# ============================================================================
# API 48: GET /api/recordings/{recording_id}/stream - Stream Recording
# ============================================================================

@router.get("/{recording_id}/stream")
def stream_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Stream a recording file (for in-browser playback)
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    try:
        # Get presigned URL for streaming (if using S3)
        stream_url = storage_service.get_presigned_url(
            recording.recording_url,
            expiration=3600  # 1 hour
        )
        
        return {
            "recording_id": recording_id,
            "stream_url": stream_url,
            "duration_seconds": recording.duration_seconds,
            "file_format": recording.file_format,
            "expires_in": 3600
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error streaming recording: {str(e)}"
        )


# ============================================================================
# API 49: GET /api/recordings/{recording_id}/transcription - Get Transcription
# ============================================================================

@router.get("/{recording_id}/transcription")
def get_transcription(
    recording_id: int,
    format: str = Query("text", pattern="^(text|json|srt)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get transcription of a recording
    
    Formats:
    - text: Plain text transcription
    - json: Structured JSON with timestamps (if available)
    - srt: SRT subtitle format
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    if not recording.transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcription not available for this recording"
        )
    
    # Get call details
    call = db.query(Call).filter(Call.id == recording.call_id).first()
    
    if format == "text":
        return {
            "recording_id": recording_id,
            "call_id": recording.call_id,
            "transcription": recording.transcription,
            "language": recording.transcription_language,
            "duration_seconds": recording.duration_seconds
        }
    
    elif format == "json":
        # Return structured format
        return {
            "recording_id": recording_id,
            "call_id": recording.call_id,
            "transcription": recording.transcription,
            "language": recording.transcription_language,
            "duration_seconds": recording.duration_seconds,
            "call_details": {
                "to_number": call.to_number if call else None,
                "from_number": call.from_number if call else None,
                "status": call.status.value if call else None
            }
        }
    
    elif format == "srt":
        # Generate SRT format (simplified - real implementation would need timestamps)
        srt_content = f"1\n00:00:00,000 --> 00:00:{recording.duration_seconds},000\n{recording.transcription}\n"
        
        return Response(
            content=srt_content,
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename=recording_{recording_id}.srt"
            }
        )


# ============================================================================
# API 50: GET /api/recordings/{recording_id}/sentiment - Get Sentiment Analysis
# ============================================================================

@router.get("/{recording_id}/sentiment")
def get_sentiment(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get sentiment analysis of a recording
    
    Returns sentiment, score, and extracted keywords
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    # If sentiment not analyzed yet, do basic analysis
    if not recording.sentiment and recording.transcription:
        # Simple sentiment analysis (in production, use proper NLP)
        transcription_lower = recording.transcription.lower()
        
        positive_words = ['good', 'great', 'excellent', 'happy', 'thanks', 'perfect']
        negative_words = ['bad', 'terrible', 'angry', 'upset', 'problem', 'issue']
        
        positive_count = sum(1 for word in positive_words if word in transcription_lower)
        negative_count = sum(1 for word in negative_words if word in transcription_lower)
        
        if positive_count > negative_count:
            recording.sentiment = "positive"
            recording.sentiment_score = 0.7
        elif negative_count > positive_count:
            recording.sentiment = "negative"
            recording.sentiment_score = 0.3
        else:
            recording.sentiment = "neutral"
            recording.sentiment_score = 0.5
        
        db.commit()
    
    return {
        "recording_id": recording_id,
        "sentiment": recording.sentiment or "unknown",
        "sentiment_score": recording.sentiment_score,
        "confidence": "high" if recording.sentiment_score and abs(recording.sentiment_score - 0.5) > 0.2 else "medium",
        "keywords": recording.keywords.split(',') if recording.keywords else [],
        "transcription_available": bool(recording.transcription)
    }


# ============================================================================
# API 51: POST /api/recordings/bulk-download - Bulk Download
# ============================================================================

@router.post("/bulk-download")
def bulk_download(
    download_request: BulkDownloadRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Download multiple recordings as a ZIP file
    
    Maximum 50 recordings per request
    """
    if len(download_request.recording_ids) > 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 50 recordings per bulk download"
        )
    
    # Fetch recordings
    recordings = db.query(Recording).filter(
        Recording.id.in_(download_request.recording_ids),
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).all()
    
    if not recordings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No recordings found"
        )
    
    try:
        # Create ZIP file in memory
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for recording in recordings:
                try:
                    # Download file
                    file_content = storage_service.download_file(recording.recording_url)
                    
                    # Add to ZIP
                    file_name = f"recording_{recording.id}_{recording.call_id}.{recording.file_format}"
                    zip_file.writestr(file_name, file_content)
                    
                    # Add transcription if available
                    if recording.transcription:
                        txt_name = f"recording_{recording.id}_{recording.call_id}_transcription.txt"
                        zip_file.writestr(txt_name, recording.transcription)
                
                except Exception as e:
                    # Skip failed recordings but continue with others
                    continue
        
        # Prepare response
        zip_buffer.seek(0)
        
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename=recordings_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.zip"
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating bulk download: {str(e)}"
        )


# ============================================================================
# API 52: POST /api/recordings/{recording_id}/share - Share Recording
# ============================================================================

@router.post("/{recording_id}/share")
def share_recording(
    recording_id: int,
    share_request: RecordingShareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a temporary shareable link for a recording
    
    Link expires after specified hours (default: 24 hours)
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    # Validate expiration
    if share_request.expiration_hours < 1 or share_request.expiration_hours > 168:  # Max 7 days
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expiration must be between 1 and 168 hours (7 days)"
        )
    
    try:
        # Generate presigned URL
        expiration_seconds = share_request.expiration_hours * 3600
        share_url = storage_service.get_presigned_url(
            recording.recording_url,
            expiration=expiration_seconds
        )
        
        expiration_time = datetime.utcnow() + timedelta(hours=share_request.expiration_hours)
        
        return {
            "recording_id": recording_id,
            "share_url": share_url,
            "expires_at": expiration_time,
            "expires_in_hours": share_request.expiration_hours,
            "note": "This link will expire and become invalid after the specified time"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating share link: {str(e)}"
        )


# ============================================================================
# API 53: DELETE /api/recordings/{recording_id} - Delete Recording
# ============================================================================

@router.delete("/{recording_id}")
def delete_recording(
    recording_id: int,
    permanent: bool = Query(False, description="Permanently delete (true) or soft delete (false)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a recording
    
    - permanent=false: Soft delete (can be recovered)
    - permanent=true: Permanently delete from storage
    """
    recording = db.query(Recording).filter(
        Recording.id == recording_id,
        Recording.user_id == current_user.id
    ).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    if permanent:
        # Permanently delete from storage and database
        try:
            storage_service.delete_file(recording.recording_url)
        except Exception as e:
            # Log error but continue with database deletion
            pass
        
        db.delete(recording)
        db.commit()
        
        return {
            "message": "Recording permanently deleted",
            "recording_id": recording_id,
            "permanent": True
        }
    else:
        # Soft delete
        recording.is_deleted = True
        recording.deleted_at = datetime.utcnow()
        db.commit()
        
        return {
            "message": "Recording soft deleted (can be recovered)",
            "recording_id": recording_id,
            "permanent": False,
            "deleted_at": recording.deleted_at
        }


# ============================================================================
# API 54: POST /api/recordings/search - Advanced Search
# ============================================================================

@router.post("/search")
def search_recordings(
    search_request: RecordingSearchRequest,
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Advanced search for recordings
    
    Search by:
    - Transcription content
    - Call ID
    - Date range
    - Sentiment
    - Duration range
    """
    query = db.query(Recording).filter(
        Recording.user_id == current_user.id,
        Recording.is_deleted == False
    )
    
    # Search term (searches in transcription and keywords)
    if search_request.search_term:
        search_filter = or_(
            Recording.transcription.ilike(f"%{search_request.search_term}%"),
            Recording.keywords.ilike(f"%{search_request.search_term}%")
        )
        query = query.filter(search_filter)
    
    # Call ID filter
    if search_request.call_id:
        query = query.filter(Recording.call_id == search_request.call_id)
    
    # Date range
    if search_request.start_date:
        query = query.filter(Recording.created_at >= search_request.start_date)
    if search_request.end_date:
        query = query.filter(Recording.created_at <= search_request.end_date)
    
    # Sentiment filter
    if search_request.sentiment:
        query = query.filter(Recording.sentiment.ilike(f"%{search_request.sentiment}%"))
    
    # Duration filters
    if search_request.min_duration:
        query = query.filter(Recording.duration_seconds >= search_request.min_duration)
    if search_request.max_duration:
        query = query.filter(Recording.duration_seconds <= search_request.max_duration)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    recordings = query.order_by(desc(Recording.created_at)).offset(offset).limit(page_size).all()
    
    return {
        "recordings": recordings,
        "total": total,
        "page": page,
        "page_size": page_size,
        "search_criteria": search_request.model_dump(exclude_none=True)
    }


# ============================================================================
# BONUS API: GET /api/recordings/stats - Recording Statistics
# ============================================================================

@router.get("/stats")
def get_recording_stats(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get recording statistics
    
    - Total recordings
    - Total duration
    - Total storage used
    - Sentiment distribution
    - Recent activity
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get recordings in date range
    recordings = db.query(Recording).filter(
        Recording.user_id == current_user.id,
        Recording.is_deleted == False,
        Recording.created_at >= start_date
    ).all()
    
    # Calculate statistics
    total_recordings = len(recordings)
    total_duration = sum(r.duration_seconds for r in recordings)
    total_size_bytes = sum(r.file_size_bytes for r in recordings)
    
    # Sentiment distribution
    sentiment_dist = {
        "positive": len([r for r in recordings if r.sentiment == "positive"]),
        "neutral": len([r for r in recordings if r.sentiment == "neutral"]),
        "negative": len([r for r in recordings if r.sentiment == "negative"]),
        "unknown": len([r for r in recordings if not r.sentiment])
    }
    
    # Average duration
    avg_duration = total_duration / total_recordings if total_recordings > 0 else 0
    
    # Storage in MB/GB
    total_size_mb = total_size_bytes / (1024 * 1024)
    total_size_gb = total_size_mb / 1024
    
    return {
        "period_days": days,
        "total_recordings": total_recordings,
        "total_duration_seconds": total_duration,
        "total_duration_hours": round(total_duration / 3600, 2),
        "average_duration_seconds": round(avg_duration, 2),
        "total_storage_mb": round(total_size_mb, 2),
        "total_storage_gb": round(total_size_gb, 2),
        "sentiment_distribution": sentiment_dist,
        "transcription_available": len([r for r in recordings if r.transcription]),
        "transcription_rate": round(len([r for r in recordings if r.transcription]) / total_recordings * 100, 2) if total_recordings > 0 else 0
    }