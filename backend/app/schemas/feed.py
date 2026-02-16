from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class FeedBase(BaseModel):
    name: str
    url: str
    category: Optional[str] = None


class FeedCreate(FeedBase):
    pass


class FeedResponse(FeedBase):
    id: UUID
    is_active: bool
    last_fetched_at: Optional[datetime]
    health_status: str
    created_at: datetime

    class Config:
        from_attributes = True
