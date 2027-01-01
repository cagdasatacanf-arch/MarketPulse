import uuid
import enum
from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class FeedHealth(str, enum.Enum):
    HEALTHY = "healthy"
    STALE = "stale"
    ERROR = "error"


class RSSFeed(Base):
    __tablename__ = "rss_feeds"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    url = Column(String(2000), nullable=False, unique=True)
    category = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    last_fetched_at = Column(DateTime, nullable=True)
    health_status = Column(SAEnum(FeedHealth), default=FeedHealth.HEALTHY)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<RSSFeed {self.name}>"
