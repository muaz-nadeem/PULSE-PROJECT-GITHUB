from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/", response_model=List[schemas.GoalResponse])
def get_goals(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goals = db.query(models.Goal).filter(
        models.Goal.user_id == current_user.id
    ).all()
    return goals

@router.post("/", response_model=schemas.GoalResponse)
def create_goal(
    goal: schemas.GoalCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal_data = goal.dict()
    milestones_data = goal_data.pop("milestones", [])
    
    db_goal = models.Goal(**goal_data, user_id=current_user.id)
    db.add(db_goal)
    db.flush()
    
    # Add milestones
    for idx, milestone_data in enumerate(milestones_data):
        milestone = models.Milestone(
            **milestone_data,
            goal_id=db_goal.id,
            order=idx
        )
        db.add(milestone)
    
    db.commit()
    db.refresh(db_goal)
    return db_goal

@router.get("/{goal_id}", response_model=schemas.GoalResponse)
def get_goal(
    goal_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(models.Goal).filter(
        models.Goal.id == goal_id,
        models.Goal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    return goal

@router.put("/{goal_id}", response_model=schemas.GoalResponse)
def update_goal(
    goal_id: str,
    goal_update: schemas.GoalUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(models.Goal).filter(
        models.Goal.id == goal_id,
        models.Goal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    update_data = goal_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(goal, field, value)
    
    db.commit()
    db.refresh(goal)
    return goal

@router.delete("/{goal_id}")
def delete_goal(
    goal_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(models.Goal).filter(
        models.Goal.id == goal_id,
        models.Goal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(goal)
    db.commit()
    return {"message": "Goal deleted successfully"}

@router.post("/{goal_id}/milestones", response_model=schemas.MilestoneResponse)
def add_milestone(
    goal_id: str,
    milestone: schemas.MilestoneCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(models.Goal).filter(
        models.Goal.id == goal_id,
        models.Goal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Get max order
    max_order = db.query(models.Milestone).filter(
        models.Milestone.goal_id == goal_id
    ).count()
    
    db_milestone = models.Milestone(
        **milestone.dict(),
        goal_id=goal_id,
        order=max_order
    )
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    return db_milestone

@router.put("/{goal_id}/milestones/{milestone_id}")
def toggle_milestone(
    goal_id: str,
    milestone_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(models.Goal).filter(
        models.Goal.id == goal_id,
        models.Goal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    milestone = db.query(models.Milestone).filter(
        models.Milestone.id == milestone_id,
        models.Milestone.goal_id == goal_id
    ).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
    
    milestone.completed = not milestone.completed
    if milestone.completed:
        from datetime import datetime
        milestone.completed_date = datetime.utcnow()
    else:
        milestone.completed_date = None
    
    # Recalculate goal progress
    total_milestones = db.query(models.Milestone).filter(
        models.Milestone.goal_id == goal_id
    ).count()
    completed_milestones = db.query(models.Milestone).filter(
        models.Milestone.goal_id == goal_id,
        models.Milestone.completed == True
    ).count()
    
    goal.progress = int((completed_milestones / total_milestones * 100)) if total_milestones > 0 else 0
    if goal.progress == 100:
        goal.status = "completed"
    
    db.commit()
    db.refresh(milestone)
    return milestone


