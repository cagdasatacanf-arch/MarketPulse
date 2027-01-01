"""Article ingestion service - fetches feeds, processes articles, stores in DB."""

import asyncio
import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.article import Article
from app.models.feed import RSSFeed, FeedHealth
from app.models.ticker import Ticker
from app.models.theme import Theme
from app.services.feed_fetcher import fetch_feed
from app.services.relevance_scoring import compute_relevance_score
from app.services.theme_matching import match_themes

logger = logging.getLogger(__name__)


async def ingest_feeds(db: AsyncSession) -> dict:
    """Fetch all active feeds and ingest new articles."""
    stats = {"feeds_processed": 0, "articles_added": 0, "errors": 0}

    # Get all active feeds
    result = await db.execute(select(RSSFeed).where(RSSFeed.is_active == True))
    feeds = result.scalars().all()

    if not feeds:
        logger.info("No active feeds to process")
        return stats

    # Get watchlist tickers for relevance scoring
    result = await db.execute(select(Ticker).where(Ticker.is_watchlisted == True))
    watchlist = result.scalars().all()
    watchlist_tickers = {t.symbol for t in watchlist}

    # Get active themes for theme matching
    result = await db.execute(select(Theme).where(Theme.is_active == True))
    themes = result.scalars().all()
    active_themes = [{"name": t.name, "keywords": t.keywords} for t in themes]

    # Fetch together, so that slow feeds do not add up
    fetched = await asyncio.gather(
        *(fetch_feed(feed.url) for feed in feeds), return_exceptions=True
    )

    for feed, articles in zip(feeds, fetched):
        if isinstance(articles, Exception):
            logger.warning(f"Could not fetch feed {feed.name}: {articles!r}")
            feed.health_status = FeedHealth.ERROR
            stats["errors"] += 1
            continue

        name = feed.name
        added = 0
        try:
            # A savepoint per feed: a failed insert must not undo the other feeds
            async with db.begin_nested():
                for article_data in articles:
                    # Check if article already exists (by URL)
                    existing = await db.execute(
                        select(Article).where(Article.source_url == article_data["source_url"])
                    )
                    if existing.scalar_one_or_none():
                        continue

                    # Match themes
                    full_text = f"{article_data['title']} {article_data.get('summary', '')}"
                    article_data["themes"] = match_themes(full_text, active_themes)

                    # Compute relevance score
                    article_data["relevance_score"] = compute_relevance_score(
                        tickers=article_data["tickers"],
                        sectors=article_data["sectors"],
                        themes=article_data["themes"],
                        source=article_data["source"],
                        published_at=article_data["published_at"],
                        urgency=article_data["urgency"],
                        watchlist_tickers=watchlist_tickers,
                        active_themes=active_themes,
                        has_summary=bool(article_data.get("summary")),
                    )

                    # Create article
                    article = Article(**article_data)
                    db.add(article)
                    added += 1
            stats["feeds_processed"] += 1
            stats["articles_added"] += added

            # Update feed status
            feed.last_fetched_at = datetime.utcnow()
            feed.health_status = FeedHealth.HEALTHY

        except Exception as e:
            logger.error(f"Error processing feed {name}: {e}")
            feed.health_status = FeedHealth.ERROR
            stats["errors"] += 1

    await db.commit()
    logger.info(
        f"Ingestion complete: {stats['feeds_processed']} feeds, "
        f"{stats['articles_added']} new articles, {stats['errors']} errors"
    )
    return stats
