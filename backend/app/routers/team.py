from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/members", response_model=List[schemas.TeamMemberResponse])
def get_team_members(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    members = db.query(models.TeamMember).filter(
        models.TeamMember.user_id == current_user.id
    ).all()
    return members

@router.post("/members", response_model=schemas.TeamMemberResponse)
def add_team_member(
    member: schemas.TeamMemberCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_member = models.TeamMember(**member.dict(), user_id=current_user.id)
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member


