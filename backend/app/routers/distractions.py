from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/", response_model=List[schemas.DistractionResponse])
def get_distractions(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    distractions = db.query(models.Distraction).filter(
        models.Distraction.user_id == current_user.id
    ).order_by(models.Distraction.date.desc()).all()
    return distractions

@router.post("/", response_model=schemas.DistractionResponse)
def create_distraction(
    distraction: schemas.DistractionCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_distraction = models.Distraction(**distraction.dict(), user_id=current_user.id)
    db.add(db_distraction)
    db.commit()
    db.refresh(db_distraction)
    return db_distraction

@router.delete("/{distraction_id}")
def delete_distraction(
    distraction_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    distraction = db.query(models.Distraction).filter(
        models.Distraction.id == distraction_id,
        models.Distraction.user_id == current_user.id
    ).first()
    if not distraction:
        raise HTTPException(status_code=404, detail="Distraction not found")
    
    db.delete(distraction)
    db.commit()
    return {"message": "Distraction deleted successfully"}


