from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from app.database import get_db
from app import models, auth

router = APIRouter()

class BlockingSettingsResponse(BaseModel):
    blockedApps: List[str]
    blockingMode: str  # strict, standard, relaxed

@router.get("/blocking", response_model=BlockingSettingsResponse)
def get_blocking_settings(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's blocking settings for extension"""
    # For now, return default settings
    # In a full implementation, you'd store this in a UserSettings model
    # For this implementation, we'll return defaults that match the frontend store
    return BlockingSettingsResponse(
        blockedApps=["Instagram", "TikTok", "YouTube"],
        blockingMode="standard"
    )

