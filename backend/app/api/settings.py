"""Settings API endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/settings", tags=["settings"])

# In-memory settings for MVP (would be in DB for production)
_settings = {
    "feed_refresh_interval": 15,
    "urgency_notifications": True,
    "dark_mode": True,
    "max_articles_per_page": 20,
}


class SettingsUpdate(BaseModel):
    feed_refresh_interval: Optional[int] = None
    urgency_notifications: Optional[bool] = None
    dark_mode: Optional[bool] = None
    max_articles_per_page: Optional[int] = None


@router.get("")
async def get_settings():
    """Get user settings."""
    return _settings


@router.put("")
async def update_settings(update: SettingsUpdate):
    """Update user settings."""
    for key, value in update.model_dump(exclude_none=True).items():
        _settings[key] = value
    return _settings
