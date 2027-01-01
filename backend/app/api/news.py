"""News API endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func, desc, or_, any_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.article import Article
from app.schemas.article import ArticleResponse, ArticleListResponse, TrendingTickerResponse

router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("", response_model=ArticleListResponse)
async def get_news(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sector: Optional[str] = None,
    ticker: Optional[str] = None,
    theme: Optional[str] = None,
    urgency_only: bool = False,
    sort_by: str = Query("relevance", regex="^(relevance|date)$"),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated news feed with filters."""
    query = select(Article)

    # Apply filters
    if sector:
        query = query.where(Article.sectors.any(sector))
    if ticker:
        query = query.where(Article.tickers.any(ticker))
    if theme:
        query = query.where(Article.themes.any(theme))
    if urgency_only:
        query = query.where(Article.urgency == True)
    if search:
        search_filter = or_(
            Article.title.ilike(f"%{search}%"),
            Article.summary.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()

    # Sort
    if sort_by == "relevance":
        query = query.order_by(desc(Article.relevance_score), desc(Article.published_at))
    else:
        query = query.order_by(desc(Article.published_at))

    # Paginate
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


@router.get("/trending", response_model=list[TrendingTickerResponse])
async def get_trending(
    hours: int = Query(24, ge=1, le=168),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get trending tickers by mention count in the last N hours."""
    from datetime import datetime, timedelta

    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = select(Article).where(Article.published_at >= cutoff)
    result = await db.execute(query)
    articles = result.scalars().all()

    # Count ticker mentions
    ticker_stats: dict[str, dict] = {}
    for article in articles:
        if article.tickers:
            for ticker in article.tickers:
                if ticker not in ticker_stats:
                    ticker_stats[ticker] = {"count": 0, "sentiment_sum": 0.0}
                ticker_stats[ticker]["count"] += 1
                ticker_stats[ticker]["sentiment_sum"] += article.sentiment_score

    # Sort by count and return top N
    trending = []
    for symbol, stats in sorted(ticker_stats.items(), key=lambda x: x[1]["count"], reverse=True)[:limit]:
        avg_sentiment = stats["sentiment_sum"] / stats["count"] if stats["count"] > 0 else 0.0
        trending.append(TrendingTickerResponse(
            symbol=symbol,
            mention_count=stats["count"],
            avg_sentiment=round(avg_sentiment, 3),
        ))

    return trending


@router.get("/urgent", response_model=list[ArticleResponse])
async def get_urgent(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get urgent/breaking news articles."""
    query = (
        select(Article)
        .where(Article.urgency == True)
        .order_by(desc(Article.published_at))
        .limit(limit)
    )
    result = await db.execute(query)
    articles = result.scalars().all()
    return [ArticleResponse.model_validate(a) for a in articles]


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a single article by ID."""
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return ArticleResponse.model_validate(article)
