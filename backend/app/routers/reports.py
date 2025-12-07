from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.database import get_db
from app import models, auth

router = APIRouter()

@router.get("/weekly")
def get_weekly_report(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=today.weekday())
    
    week_sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id,
        func.date(models.FocusSession.date) >= week_start
    ).all()
    
    week_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id,
        func.date(models.Task.created_at) >= week_start
    ).all()
    
    return {
        "focusSessions": len(week_sessions),
        "focusTime": sum(s.duration for s in week_sessions),
        "tasksCompleted": len([t for t in week_tasks if t.completed]),
        "tasksTotal": len(week_tasks),
    }

@router.get("/monthly")
def get_monthly_report(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    today = datetime.utcnow().date()
    month_start = today.replace(day=1)
    
    month_sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id,
        func.date(models.FocusSession.date) >= month_start
    ).all()
    
    month_tasks = db.query(models.Task).filter(
        models.Task.user_id == current_user.id,
        func.date(models.Task.created_at) >= month_start
    ).all()
    
    return {
        "focusSessions": len(month_sessions),
        "focusTime": sum(s.duration for s in month_sessions) / 60,  # hours
        "tasksCompleted": len([t for t in month_tasks if t.completed]),
        "tasksTotal": len(month_tasks),
    }


