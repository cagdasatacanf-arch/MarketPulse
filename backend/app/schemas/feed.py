from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from app.schemas.types import UTCDatetime


class FeedBase(BaseModel):
    name: str
    url: str
    category: Optional[str] = None


class FeedCreate(FeedBase):
    pass


class FeedResponse(FeedBase):
    id: UUID
    is_active: bool
    last_fetched_at: Optional[UTCDatetime]
    health_status: str
    created_at: UTCDatetime

    class Config:
        from_attributes = True
