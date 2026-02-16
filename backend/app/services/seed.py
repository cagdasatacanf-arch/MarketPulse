"""Seed default data - feeds, themes, and watchlist tickers."""

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.feed import RSSFeed
from app.models.theme import Theme
from app.models.ticker import Ticker
from app.services.feed_fetcher import get_default_feeds

logger = logging.getLogger(__name__)

DEFAULT_THEMES = [
    {
        "name": "SaaSapocalypse",
        "keywords": ["SaaS disruption", "AI replacing software", "software obsolete",
                      "vertical AI", "AI agents replacing", "SaaS decline", "SaaSapocalypse"],
    },
    {
        "name": "Defense Supercycle",
        "keywords": ["defense spending", "military budget", "NATO spending", "defense supercycle",
                      "rearmament", "munitions", "Pentagon budget", "defense contract"],
    },
    {
        "name": "Nuclear Renaissance",
        "keywords": ["SMR", "small modular reactor", "nuclear energy", "NuScale", "Oklo",
                      "Cameco", "uranium", "nuclear power", "nuclear renaissance", "fusion energy"],
    },
    {
        "name": "Humanoid Robotics",
        "keywords": ["humanoid robot", "Figure", "Tesla Bot", "Optimus", "robotics",
                      "humanoid", "bipedal robot", "robot workforce"],
    },
    {
        "name": "Precious Metals",
        "keywords": ["gold price", "silver price", "precious metals", "gold rally",
                      "silver rally", "gold mining", "central bank gold", "de-dollarization"],
    },
    {
        "name": "AI Infrastructure",
        "keywords": ["data center", "GPU demand", "AI chips", "AI infrastructure",
                      "hyperscaler", "AI capex", "NVIDIA earnings", "AI spending"],
    },
]

DEFAULT_WATCHLIST = [
    {"symbol": "NVDA", "company_name": "NVIDIA Corporation", "sector": "Technology"},
    {"symbol": "MSFT", "company_name": "Microsoft Corporation", "sector": "Technology"},
    {"symbol": "GOOGL", "company_name": "Alphabet Inc.", "sector": "Technology"},
    {"symbol": "PLTR", "company_name": "Palantir Technologies", "sector": "Technology"},
    {"symbol": "TSLA", "company_name": "Tesla Inc.", "sector": "Technology"},
    {"symbol": "LMT", "company_name": "Lockheed Martin", "sector": "Defense & Aerospace"},
    {"symbol": "RTX", "company_name": "RTX Corporation", "sector": "Defense & Aerospace"},
    {"symbol": "NOC", "company_name": "Northrop Grumman", "sector": "Defense & Aerospace"},
    {"symbol": "CCJ", "company_name": "Cameco Corporation", "sector": "Energy"},
    {"symbol": "SMR", "company_name": "NuScale Power", "sector": "Energy"},
    {"symbol": "OKLO", "company_name": "Oklo Inc.", "sector": "Energy"},
    {"symbol": "CEG", "company_name": "Constellation Energy", "sector": "Energy"},
    {"symbol": "GLD", "company_name": "SPDR Gold Trust", "sector": "Commodities"},
    {"symbol": "GOLD", "company_name": "Barrick Gold", "sector": "Commodities"},
    {"symbol": "JPM", "company_name": "JPMorgan Chase", "sector": "Financials"},
]


async def seed_default_data(db: AsyncSession):
    """Seed the database with default feeds, themes, and watchlist if empty."""

    # Seed RSS feeds
    result = await db.execute(select(RSSFeed).limit(1))
    if not result.scalar_one_or_none():
        logger.info("Seeding default RSS feeds...")
        for feed_data in get_default_feeds():
            feed = RSSFeed(
                name=feed_data["name"],
                url=feed_data["url"],
                category=feed_data.get("category"),
            )
            db.add(feed)
        await db.commit()
        logger.info(f"Seeded {len(get_default_feeds())} RSS feeds")

    # Seed themes
    result = await db.execute(select(Theme).limit(1))
    if not result.scalar_one_or_none():
        logger.info("Seeding default themes...")
        for theme_data in DEFAULT_THEMES:
            theme = Theme(name=theme_data["name"], keywords=theme_data["keywords"])
            db.add(theme)
        await db.commit()
        logger.info(f"Seeded {len(DEFAULT_THEMES)} themes")

    # Seed watchlist
    result = await db.execute(select(Ticker).limit(1))
    if not result.scalar_one_or_none():
        logger.info("Seeding default watchlist...")
        for ticker_data in DEFAULT_WATCHLIST:
            ticker = Ticker(**ticker_data, is_watchlisted=True)
            db.add(ticker)
        await db.commit()
        logger.info(f"Seeded {len(DEFAULT_WATCHLIST)} watchlist tickers")
