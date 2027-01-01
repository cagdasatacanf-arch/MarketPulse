import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, Enum as SAEnum, Index
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB

from app.core.database import Base

import enum


class ArticleType(str, enum.Enum):
    NEWS = "news"
    FILING = "filing"
    SOCIAL = "social"
    ANALYSIS = "analysis"


class Article(Base):
    __tablename__ = "articles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    source = Column(String(100), nullable=False)
    source_url = Column(String(2000), nullable=False, unique=True)
    published_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    fetched_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    summary = Column(Text, nullable=True)
    full_text = Column(Text, nullable=True)
    tickers = Column(ARRAY(String), default=[])
    sectors = Column(ARRAY(String), default=[])
    themes = Column(ARRAY(String), default=[])
    sentiment_score = Column(Float, default=0.0)  # -1 to 1
    relevance_score = Column(Float, default=0.0)  # 0 to 100
    urgency = Column(Boolean, default=False)
    urgency_reason = Column(String(500), nullable=True)
    article_type = Column(SAEnum(ArticleType), default=ArticleType.NEWS)
    metadata_ = Column("metadata", JSONB, default={})

    __table_args__ = (
        Index("ix_articles_published_at", "published_at"),
        Index("ix_articles_relevance_score", "relevance_score"),
        Index("ix_articles_tickers", "tickers", postgresql_using="gin"),
        Index("ix_articles_sectors", "sectors", postgresql_using="gin"),
        Index("ix_articles_urgency", "urgency"),
    )

    def __repr__(self):
        return f"<Article {self.title[:50]}>"
