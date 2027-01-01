from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from app.schemas.types import UTCDatetime


class ArticleBase(BaseModel):
    title: str
    source: str
    source_url: str
    summary: Optional[str] = None
    tickers: list[str] = []
    sectors: list[str] = []
    themes: list[str] = []
    sentiment_score: float = 0.0
    relevance_score: float = 0.0
    urgency: bool = False
    urgency_reason: Optional[str] = None
    article_type: str = "news"


class ArticleCreate(ArticleBase):
    published_at: Optional[datetime] = None
    full_text: Optional[str] = None


class ArticleResponse(ArticleBase):
    id: UUID
    published_at: UTCDatetime
    fetched_at: UTCDatetime

    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    articles: list[ArticleResponse]
    total: int
    page: int
    page_size: int


class TrendingTickerResponse(BaseModel):
    symbol: str
    mention_count: int
    avg_sentiment: float
