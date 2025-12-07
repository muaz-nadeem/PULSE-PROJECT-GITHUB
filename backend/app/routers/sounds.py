from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, auth

router = APIRouter()

@router.get("/presets")
def get_sound_presets(current_user: models.User = Depends(auth.get_current_user)):
    # Return default presets (can be stored in DB later)
    return [
        {"id": "white_noise_1", "name": "White Noise", "type": "white_noise", "icon": "🌊"},
        {"id": "rain_1", "name": "Rain", "type": "nature", "icon": "🌧️"},
        {"id": "forest_1", "name": "Forest", "type": "nature", "icon": "🌲"},
        {"id": "coffee_1", "name": "Coffee Shop", "type": "ambient", "icon": "☕"},
        {"id": "ocean_1", "name": "Ocean Waves", "type": "nature", "icon": "🌊"},
        {"id": "focus_1", "name": "Deep Focus", "type": "focus", "icon": "🎵"},
    ]


