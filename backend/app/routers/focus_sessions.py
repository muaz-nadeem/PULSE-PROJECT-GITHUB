from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/", response_model=List[schemas.FocusSessionResponse])
def get_focus_sessions(
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    sessions = db.query(models.FocusSession).filter(
        models.FocusSession.user_id == current_user.id
    ).offset(skip).limit(limit).order_by(models.FocusSession.date.desc()).all()
    return sessions

@router.post("/", response_model=schemas.FocusSessionResponse)
def create_focus_session(
    session: schemas.FocusSessionCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_session = models.FocusSession(**session.dict(), user_id=current_user.id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.get("/{session_id}", response_model=schemas.FocusSessionResponse)
def get_focus_session(
    session_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(models.FocusSession).filter(
        models.FocusSession.id == session_id,
        models.FocusSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Focus session not found")
    return session


