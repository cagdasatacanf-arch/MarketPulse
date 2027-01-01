"""Sectors API endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.article import Article
from app.schemas.article import ArticleResponse, ArticleListResponse
from app.services.sector_classification import SECTOR_KEYWORDS

router = APIRouter(prefix="/api/sectors", tags=["sectors"])

# Sector routes use :path because "Macro / Economy" contains a slash
SECTOR_NAMES = list(SECTOR_KEYWORDS.keys())


@router.get("")
async def get_sectors(db: AsyncSession = Depends(get_db)):
    """Get all sectors with article counts and average sentiment."""
    sectors = []
    for sector_name in SECTOR_NAMES:
        query = select(
            func.count(Article.id),
            func.coalesce(func.avg(Article.sentiment_score), 0.0),
        ).where(Article.sectors.any(sector_name))

        result = await db.execute(query)
        row = result.one()
        count, avg_sentiment = row

        sectors.append({
            "name": sector_name,
            "article_count": count,
            "avg_sentiment": round(float(avg_sentiment), 3),
        })

    return sectors


@router.get("/{sector_name:path}/news", response_model=ArticleListResponse)
async def get_sector_news(
    sector_name: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get news articles for a specific sector."""
    query = (
        select(Article)
        .where(Article.sectors.any(sector_name))
        .order_by(desc(Article.published_at))
    )

    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    articles = result.scalars().all()

    return ArticleListResponse(
        articles=[ArticleResponse.model_validate(a) for a in articles],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{sector_name:path}/sentiment")
async def get_sector_sentiment(
    sector_name: str,
    days: int = Query(7, ge=1, le=30),
    db: AsyncSession = Depends(get_db),
):
    """Get sentiment trend data for a sector over the last N days."""
    from datetime import datetime, timedelta

    cutoff = datetime.utcnow() - timedelta(days=days)
    query = (
        select(Article)
        .where(Article.sectors.any(sector_name))
        .where(Article.published_at >= cutoff)
        .order_by(Article.published_at)
    )
    result = await db.execute(query)
    articles = result.scalars().all()

    # Group by date
    daily_sentiment: dict[str, dict] = {}
    for article in articles:
        date_key = article.published_at.strftime("%Y-%m-%d")
        if date_key not in daily_sentiment:
            daily_sentiment[date_key] = {"sum": 0.0, "count": 0}
        daily_sentiment[date_key]["sum"] += article.sentiment_score
        daily_sentiment[date_key]["count"] += 1

    trend = []
    for date_key in sorted(daily_sentiment.keys()):
        stats = daily_sentiment[date_key]
        avg = stats["sum"] / stats["count"] if stats["count"] > 0 else 0.0
        trend.append({
            "date": date_key,
            "avg_sentiment": round(avg, 3),
            "article_count": stats["count"],
        })

    return trend
