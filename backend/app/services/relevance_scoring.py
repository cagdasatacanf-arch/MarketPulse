"""Compute relevance scores for articles based on watchlist, sectors, themes, and recency."""

import math
from datetime import datetime

from app.services.text_matching import INFLECTED_ENDINGS, contains_keyword


# Source credibility tiers
SOURCE_TIERS: dict[str, int] = {
    # Tier 1 - Real-time, high credibility
    "Reuters": 3, "Bloomberg": 3, "CNBC": 3, "MarketWatch": 3,
    "Financial Times": 3, "Wall Street Journal": 3, "WSJ": 3,
    # Tier 2 - Analysis
    "Seeking Alpha": 2, "Barron's": 2, "Motley Fool": 2,
    "Investor's Business Daily": 2, "IBD": 2,
    # Tier 3 - Macro
    "Federal Reserve": 3, "Treasury.gov": 3, "BLS": 3,
}

# Weights for scoring components
WEIGHTS = {
    "watchlist_match": 30,    # High weight - ticker is on watchlist
    "sector_match": 15,       # Medium weight
    "theme_match": 20,        # Medium weight
    "source_tier": 10,        # Low weight
    "recency": 15,            # Decay function
    "has_summary": 5,         # Has meaningful content
    "urgency_bonus": 5,       # Urgent articles get a boost
}


def compute_relevance_score(
    tickers: list[str],
    sectors: list[str],
    themes: list[str],
    source: str,
    published_at: datetime,
    urgency: bool,
    watchlist_tickers: set[str],
    active_themes: list[dict],
    has_summary: bool = True,
) -> float:
    """Compute relevance score (0-100) for an article."""
    score = 0.0

    # Watchlist ticker match
    if tickers:
        watchlist_matches = sum(1 for t in tickers if t in watchlist_tickers)
        if watchlist_matches > 0:
            score += min(WEIGHTS["watchlist_match"], WEIGHTS["watchlist_match"] * watchlist_matches / 2)

    # Sector match - any sector hit gets points
    if sectors:
        score += min(WEIGHTS["sector_match"], WEIGHTS["sector_match"] * len(sectors) / 3)

    # Theme match
    if themes:
        score += min(WEIGHTS["theme_match"], WEIGHTS["theme_match"] * len(themes) / 2)

    # Source credibility
    source_tier = SOURCE_TIERS.get(source, 1)
    score += WEIGHTS["source_tier"] * (source_tier / 3)

    # Recency decay - articles lose relevance over time
    hours_old = max(0, (datetime.utcnow() - published_at).total_seconds() / 3600)
    recency_factor = math.exp(-0.05 * hours_old)  # Half-life of ~14 hours
    score += WEIGHTS["recency"] * recency_factor

    # Has summary
    if has_summary:
        score += WEIGHTS["has_summary"]

    # Urgency bonus
    if urgency:
        score += WEIGHTS["urgency_bonus"]

    return min(100.0, max(0.0, round(score, 2)))


def detect_urgency(title: str, summary: str) -> tuple[bool, str | None]:
    """Detect if an article is urgent based on its content."""
    text = f"{title} {summary}"

    urgency_patterns = [
        (["earnings surprise", "beats estimate", "misses estimate", "earnings beat", "earnings miss"],
         "Earnings surprise"),
        (["fda approval", "fda reject", "fda clear"], "FDA decision"),
        (["merger", "acquisition", "acquires", "buyout", "takeover", "m&a"],
         "M&A announcement"),
        (["ceo resign", "ceo depart", "cfo resign", "cfo depart", "executive leaves"],
         "Executive departure"),
        (["sec charges", "sec investigation", "regulatory action", "sanctions"],
         "Regulatory action"),
        (["rate decision", "rate hike", "rate cut", "fed meeting", "fomc"],
         "Federal Reserve decision"),
        (["crash", "plunge", "surge", "soar", "tank", "halted"],
         "Significant price movement"),
        (["war", "invasion", "military strike", "geopolitical crisis"],
         "Geopolitical event"),
        (["breaking:", "breaking news", "just in:", "alert:"],
         "Breaking news"),
    ]

    for keywords, reason in urgency_patterns:
        for keyword in keywords:
            if contains_keyword(text, keyword, INFLECTED_ENDINGS):
                return True, reason

    return False, None
