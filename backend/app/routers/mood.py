from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date, timedelta
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.post("/", response_model=schemas.MoodEntryResponse)
def create_mood_entry(
    mood_entry: schemas.MoodEntryCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a mood entry"""
    db_entry = models.MoodEntry(
        **mood_entry.dict(),
        user_id=current_user.id
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

@router.get("/", response_model=List[schemas.MoodEntryResponse])
def get_mood_entries(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get mood entries, optionally filtered by date range"""
    query = db.query(models.MoodEntry).filter(
        models.MoodEntry.user_id == current_user.id
    )
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(models.MoodEntry.date >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date format. Use YYYY-MM-DD")
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = end.replace(hour=23, minute=59, second=59)
            query = query.filter(models.MoodEntry.date <= end)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end_date format. Use YYYY-MM-DD")
    
    return query.order_by(models.MoodEntry.date.desc()).all()

@router.get("/patterns", response_model=dict)
def get_mood_patterns(
    days: int = 30,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze mood patterns for AI scheduling"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    entries = db.query(models.MoodEntry).filter(
        models.MoodEntry.user_id == current_user.id,
        models.MoodEntry.date >= start_date
    ).order_by(models.MoodEntry.date.asc()).all()
    
    if not entries:
        return {
            "average_mood": "neutral",
            "mood_distribution": {},
            "trend": "stable",
            "pattern_days": []
        }
    
    # Mood scoring (for averaging)
    mood_scores = {
        "excellent": 5,
        "good": 4,
        "neutral": 3,
        "sad": 2,
        "very-sad": 1
    }
    
    scores = [mood_scores.get(e.mood, 3) for e in entries]
    avg_score = sum(scores) / len(scores)
    
    # Determine average mood
    if avg_score >= 4.5:
        avg_mood = "excellent"
    elif avg_score >= 3.5:
        avg_mood = "good"
    elif avg_score >= 2.5:
        avg_mood = "neutral"
    elif avg_score >= 1.5:
        avg_mood = "sad"
    else:
        avg_mood = "very-sad"
    
    # Mood distribution
    distribution = {}
    for entry in entries:
        distribution[entry.mood] = distribution.get(entry.mood, 0) + 1
    
    # Trend analysis (last 7 days vs previous 7 days)
    if len(entries) >= 14:
        recent = entries[-7:]
        previous = entries[-14:-7]
        
        recent_avg = sum(mood_scores.get(e.mood, 3) for e in recent) / len(recent)
        previous_avg = sum(mood_scores.get(e.mood, 3) for e in previous) / len(previous)
        
        if recent_avg > previous_avg + 0.3:
            trend = "improving"
        elif recent_avg < previous_avg - 0.3:
            trend = "declining"
        else:
            trend = "stable"
    else:
        trend = "insufficient_data"
    
    # Pattern by day of week
    pattern_days = {}
    for entry in entries:
        day_name = entry.date.strftime("%A")
        if day_name not in pattern_days:
            pattern_days[day_name] = []
        pattern_days[day_name].append(mood_scores.get(entry.mood, 3))
    
    # Average mood per day
    pattern_days_avg = {
        day: sum(scores) / len(scores)
        for day, scores in pattern_days.items()
    }
    
    return {
        "average_mood": avg_mood,
        "average_score": round(avg_score, 2),
        "mood_distribution": distribution,
        "trend": trend,
        "pattern_days": pattern_days_avg,
        "total_entries": len(entries),
        "entries": [
            {
                "mood": e.mood,
                "date": e.date.isoformat(),
                "notes": e.notes
            }
            for e in entries[-14:]  # Last 14 entries
        ]
    }

@router.get("/today")
def get_today_mood(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get today's mood entry if exists"""
    today = datetime.now().date()
    
    entry = db.query(models.MoodEntry).filter(
        models.MoodEntry.user_id == current_user.id,
        db.func.date(models.MoodEntry.date) == today
    ).first()
    
    if entry:
        return schemas.MoodEntryResponse.from_orm(entry)
    return None

