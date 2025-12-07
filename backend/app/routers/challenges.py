from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/", response_model=List[schemas.ChallengeResponse])
def get_challenges(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    challenges = db.query(models.Challenge).filter(
        models.Challenge.user_id == current_user.id
    ).all()
    return challenges

@router.post("/", response_model=schemas.ChallengeResponse)
def create_challenge(
    challenge: schemas.ChallengeCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_challenge = models.Challenge(**challenge.dict(), user_id=current_user.id)
    db.add(db_challenge)
    db.commit()
    db.refresh(db_challenge)
    return db_challenge


