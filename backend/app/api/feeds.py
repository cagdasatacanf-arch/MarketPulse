"""RSS Feeds API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.feed import RSSFeed
from app.schemas.feed import FeedCreate, FeedResponse

router = APIRouter(prefix="/api/feeds", tags=["feeds"])


@router.get("", response_model=list[FeedResponse])
async def get_feeds(db: AsyncSession = Depends(get_db)):
    """List all RSS feeds."""
    result = await db.execute(select(RSSFeed).order_by(RSSFeed.name))
    feeds = result.scalars().all()
    return [FeedResponse.model_validate(f) for f in feeds]


@router.post("", response_model=FeedResponse, status_code=201)
async def add_feed(feed: FeedCreate, db: AsyncSession = Depends(get_db)):
    """Add a new RSS feed."""
    # Check for duplicate URL
    result = await db.execute(select(RSSFeed).where(RSSFeed.url == feed.url))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Feed URL already exists")

    new_feed = RSSFeed(name=feed.name, url=feed.url, category=feed.category)
    db.add(new_feed)
    await db.commit()
    await db.refresh(new_feed)
    return FeedResponse.model_validate(new_feed)


@router.delete("/{feed_id}", status_code=204)
async def delete_feed(feed_id: UUID, db: AsyncSession = Depends(get_db)):
    """Remove an RSS feed."""
    result = await db.execute(select(RSSFeed).where(RSSFeed.id == feed_id))
    feed = result.scalar_one_or_none()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    await db.delete(feed)
    await db.commit()
