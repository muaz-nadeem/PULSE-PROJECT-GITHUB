from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter()

@router.get("/", response_model=List[schemas.TimeBlockResponse])
def get_time_blocks(
    date: str = None,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.TimeBlock).filter(
        models.TimeBlock.user_id == current_user.id
    )
    if date:
        query = query.filter(models.TimeBlock.date == date)
    return query.all()

@router.post("/", response_model=schemas.TimeBlockResponse)
def create_time_block(
    time_block: schemas.TimeBlockCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_time_block = models.TimeBlock(**time_block.dict(), user_id=current_user.id)
    db.add(db_time_block)
    db.commit()
    db.refresh(db_time_block)
    return db_time_block

@router.post("/batch", response_model=List[schemas.TimeBlockResponse])
def create_time_blocks_batch(
    time_blocks: List[schemas.TimeBlockCreate],
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    new_blocks = []
    for block_data in time_blocks:
        db_block = models.TimeBlock(**block_data.dict(), user_id=current_user.id)
        db.add(db_block)
        new_blocks.append(db_block)
    
    db.commit()
    for block in new_blocks:
        db.refresh(block)
    
    return new_blocks


@router.put("/{time_block_id}", response_model=schemas.TimeBlockResponse)
def update_time_block(
    time_block_id: str,
    time_block_update: schemas.TimeBlockUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    time_block = db.query(models.TimeBlock).filter(
        models.TimeBlock.id == time_block_id,
        models.TimeBlock.user_id == current_user.id
    ).first()
    if not time_block:
        raise HTTPException(status_code=404, detail="Time block not found")
    
    update_data = time_block_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(time_block, field, value)
    
    db.commit()
    db.refresh(time_block)
    return time_block

@router.delete("/{time_block_id}")
def delete_time_block(
    time_block_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    time_block = db.query(models.TimeBlock).filter(
        models.TimeBlock.id == time_block_id,
        models.TimeBlock.user_id == current_user.id
    ).first()
    if not time_block:
        raise HTTPException(status_code=404, detail="Time block not found")
    
    db.delete(time_block)
    db.commit()
    return {"message": "Time block deleted successfully"}


