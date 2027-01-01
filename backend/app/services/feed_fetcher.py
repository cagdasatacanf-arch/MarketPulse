"""RSS feed fetching and parsing service."""

from datetime import datetime, timezone
from io import BytesIO
from typing import Optional

import feedparser
import httpx
from dateutil import parser as dateparser

from app.services.ticker_detection import detect_tickers
from app.services.sector_classification import classify_sectors
from app.services.relevance_scoring import detect_urgency

# Default financial RSS feeds
DEFAULT_FEEDS = [
    {"name": "Reuters Business", "url": "https://www.reutersagency.com/feed/?taxonomy=best-sectors&post_type=best", "category": "Tier 1"},
    {"name": "CNBC Top News", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114", "category": "Tier 1"},
    {"name": "MarketWatch Top Stories", "url": "https://feeds.marketwatch.com/marketwatch/topstories/", "category": "Tier 1"},
    {"name": "MarketWatch Market Pulse", "url": "https://feeds.marketwatch.com/marketwatch/marketpulse/", "category": "Tier 1"},
    {"name": "Seeking Alpha Market News", "url": "https://seekingalpha.com/market_currents.xml", "category": "Tier 2"},
    {"name": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex", "category": "Tier 1"},
    {"name": "Investing.com News", "url": "https://www.investing.com/rss/news.rss", "category": "Tier 2"},
    {"name": "Federal Reserve Press Releases", "url": "https://www.federalreserve.gov/feeds/press_all.xml", "category": "Tier 3"},
    {"name": "SEC EDGAR Full-Text", "url": "https://efts.sec.gov/LATEST/search-index?q=%22form%22&dateRange=custom&startdt=2024-01-01&enddt=2026-12-31&forms=8-K", "category": "SEC"},
    {"name": "CNBC Investing", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069", "category": "Tier 1"},
    {"name": "CNBC Economy", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258", "category": "Tier 1"},
    {"name": "WSJ Markets", "url": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml", "category": "Tier 1"},
    {"name": "WSJ World News", "url": "https://feeds.a.dj.com/rss/RSSWorldNews.xml", "category": "Tier 1"},
    {"name": "Barrons Online", "url": "https://feeds.barrons.com/barrons/online", "category": "Tier 2"},
    {"name": "Financial Times", "url": "https://www.ft.com/?format=rss", "category": "Tier 1"},
]


async def fetch_feed(url: str, timeout: int = 30) -> list[dict]:
    """Fetch and parse an RSS feed, returning a list of article dicts.

    Raises if the feed cannot be fetched or is not a feed, so that the caller
    can record it as unhealthy.
    """
    async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
        headers = {
            "User-Agent": "MarketPulse/1.0 (Investment News Aggregator)"
        }
        response = await client.get(url, headers=headers)
        response.raise_for_status()

    # Bytes, not text: the XML declaration says how the feed is encoded
    feed = feedparser.parse(BytesIO(response.content))
    if not feed.version and not feed.entries:
        raise ValueError("response is not an RSS or Atom feed")

    articles = []
    for entry in feed.entries[:50]:  # Limit per feed
        article = parse_feed_entry(entry, url)
        if article:
            articles.append(article)

    return articles


def parse_published(entry: dict) -> datetime:
    """Get an entry's date as naive UTC, which is how the database stores dates."""
    for date_field in ["published", "updated", "created"]:
        # feedparser converts the dates it understands to UTC
        parsed = entry.get(f"{date_field}_parsed")
        if parsed:
            return datetime(*parsed[:6])

        raw_date = entry.get(date_field)
        if raw_date:
            try:
                published = dateparser.parse(raw_date)
            except (ValueError, TypeError, OverflowError):
                continue
            if published.tzinfo:
                published = published.astimezone(timezone.utc).replace(tzinfo=None)
            return published

    return datetime.utcnow()


def parse_feed_entry(entry: dict, feed_url: str) -> Optional[dict]:
    """Parse a single feed entry into an article dict."""
    title = getattr(entry, "title", None)
    link = getattr(entry, "link", None)

    if not title or not link:
        return None

    # Extract summary
    summary = ""
    if hasattr(entry, "summary"):
        summary = entry.summary
    elif hasattr(entry, "description"):
        summary = entry.description

    # Strip HTML from summary
    from bs4 import BeautifulSoup
    if summary:
        summary = BeautifulSoup(summary, "lxml").get_text(separator=" ", strip=True)
        summary = summary[:1000]  # Limit summary length

    # Detect tickers and sectors
    full_text = f"{title} {summary}"
    tickers = detect_tickers(full_text)
    sectors = classify_sectors(full_text, tickers)

    # Detect urgency
    urgency, urgency_reason = detect_urgency(title, summary)

    # Determine source name from feed URL
    source = extract_source_name(feed_url)

    return {
        "title": title.strip()[:500],  # Column limit
        "source": source,
        "source_url": link,
        "published_at": parse_published(entry),
        "fetched_at": datetime.utcnow(),
        "summary": summary,
        "tickers": tickers,
        "sectors": sectors,
        "themes": [],
        "sentiment_score": 0.0,
        "relevance_score": 0.0,
        "urgency": urgency,
        "urgency_reason": urgency_reason,
        "article_type": "news",
    }


def extract_source_name(url: str) -> str:
    """Extract a human-readable source name from a feed URL."""
    source_map = {
        "reuters": "Reuters",
        "cnbc": "CNBC",
        "marketwatch": "MarketWatch",
        "seekingalpha": "Seeking Alpha",
        "yahoo": "Yahoo Finance",
        "investing.com": "Investing.com",
        "federalreserve": "Federal Reserve",
        "sec.gov": "SEC",
        "wsj": "Wall Street Journal",
        "dj.com": "Wall Street Journal",
        "barrons": "Barron's",
        "ft.com": "Financial Times",
    }
    url_lower = url.lower()
    for key, name in source_map.items():
        if key in url_lower:
            return name
    return "Unknown"


def get_default_feeds() -> list[dict]:
    """Return the list of default financial RSS feeds."""
    return DEFAULT_FEEDS
