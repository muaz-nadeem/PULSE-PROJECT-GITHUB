from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.database import get_db
from app import models, auth

router = APIRouter()

@router.get("/")
def get_analytics(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=today.weekday())
    
    # Focus sessions
    total_sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id
    ).count()
    
    total_focus_time = db.query(func.sum(models.FocusSession.duration)).filter(
        models.FocusSession.user_id == current_user.id
    ).scalar() or 0
    
    today_sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id,
        func.date(models.FocusSession.date) == today
    ).count()
    
    week_sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id,
        func.date(models.FocusSession.date) >= week_start
    ).count()
    
    # Tasks
    total_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id
    ).count()
    
    completed_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id,
        models.Task.completed == True
    ).count()
    
    today_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id,
        func.date(models.Task.created_at) == today,
        models.Task.completed == True
    ).count()
    
    week_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id,
        func.date(models.Task.created_at) >= week_start,
        models.Task.completed == True
    ).count()
    
    # Streak calculation (simplified)
    streak_days = 0
    sessions_by_date = db.query(
        func.date(models.FocusSession.date).label('date')
    ).filter(
        models.FocusSession.user_id == current_user.id
    ).group_by('date').order_by('date').all()
    
    if sessions_by_date:
        current_date = today
        for session_date in reversed(sessions_by_date):
            if session_date.date == current_date:
                streak_days += 1
                current_date -= timedelta(days=1)
            else:
                break
    
    return {
        "totalFocusHours": total_focus_time / 60,
        "totalFocusTime": total_focus_time,
        "tasksCompletedToday": today_tasks,
        "tasksCompletedThisWeek": week_tasks,
        "averageFocusTime": total_focus_time / total_sessions if total_sessions > 0 else 0,
        "streakDays": streak_days,
        "tasksCompleted": completed_tasks,
        "focusSessions": total_sessions
    }


