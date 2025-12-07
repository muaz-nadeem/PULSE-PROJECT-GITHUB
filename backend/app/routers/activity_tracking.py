from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.post("/tabs", response_model=List[schemas.UserActivityResponse])
async def create_tab_activities(
    batch: schemas.ActivityBatchCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Batch create tab activities"""
    activities = []
    for activity_data in batch.activities:
        db_activity = models.UserActivity(
            **activity_data.dict(),
            user_id=current_user.id
        )
        db.add(db_activity)
        activities.append(db_activity)
    
    db.commit()
    for activity in activities:
        db.refresh(activity)
    
    return activities

@router.get("/tabs", response_model=List[schemas.UserActivityResponse])
def get_tab_activities(
    date_filter: Optional[str] = None,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get tab activities, optionally filtered by date (YYYY-MM-DD)"""
    query = db.query(models.UserActivity).filter(
        models.UserActivity.user_id == current_user.id
    )
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
            query = query.filter(
                db.func.date(models.UserActivity.start_time) == filter_date
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    return query.order_by(models.UserActivity.start_time.desc()).all()

@router.post("/youtube", response_model=schemas.YouTubeWatchHistoryResponse)
def create_youtube_watch(
    watch: schemas.YouTubeWatchHistoryCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Create YouTube watch history entry"""
    db_watch = models.YouTubeWatchHistory(
        **watch.dict(),
        user_id=current_user.id
    )
    db.add(db_watch)
    db.commit()
    db.refresh(db_watch)
    return db_watch

@router.get("/youtube", response_model=List[schemas.YouTubeWatchHistoryResponse])
def get_youtube_history(
    date_filter: Optional[str] = None,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get YouTube watch history, optionally filtered by date (YYYY-MM-DD)"""
    query = db.query(models.YouTubeWatchHistory).filter(
        models.YouTubeWatchHistory.user_id == current_user.id
    )
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
            query = query.filter(
                db.func.date(models.YouTubeWatchHistory.watched_at) == filter_date
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    return query.order_by(models.YouTubeWatchHistory.watched_at.desc()).all()

@router.get("/stats")
def get_activity_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get aggregated activity statistics"""
    query_activities = db.query(models.UserActivity).filter(
        models.UserActivity.user_id == current_user.id
    )
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query_activities = query_activities.filter(
                models.UserActivity.start_time >= start
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date format")
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = end.replace(hour=23, minute=59, second=59)
            query_activities = query_activities.filter(
                models.UserActivity.start_time <= end
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end_date format")
    
    activities = query_activities.all()
    
    # Calculate stats
    total_time_seconds = sum(a.duration_seconds for a in activities)
    total_time_minutes = total_time_seconds / 60
    total_time_hours = total_time_minutes / 60
    
    # Top domains
    domain_counts = {}
    for activity in activities:
        domain = activity.domain
        domain_counts[domain] = domain_counts.get(domain, 0) + activity.duration_seconds
    
    top_domains = sorted(
        domain_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )[:10]
    
    return {
        "total_activities": len(activities),
        "total_time_seconds": total_time_seconds,
        "total_time_minutes": round(total_time_minutes, 2),
        "total_time_hours": round(total_time_hours, 2),
        "top_domains": [
            {"domain": domain, "time_seconds": time}
            for domain, time in top_domains
        ]
    }

