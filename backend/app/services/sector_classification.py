"""Classify articles into sectors based on content and ticker mentions."""

from app.services.text_matching import contains_keyword

SECTOR_KEYWORDS: dict[str, list[str]] = {
    "Technology": [
        "artificial intelligence", "AI", "machine learning", "SaaS", "cloud computing",
        "semiconductor", "chip", "GPU", "software", "cybersecurity", "data center",
        "quantum computing", "big data", "API", "platform", "developer",
    ],
    "Energy": [
        "nuclear", "SMR", "small modular reactor", "uranium", "oil", "natural gas",
        "renewable", "solar", "wind", "energy", "utility", "power grid", "battery",
        "EV charging", "hydrogen", "fusion",
    ],
    "Defense & Aerospace": [
        "defense", "military", "Pentagon", "NATO", "missile", "drone", "aerospace",
        "satellite", "space", "weapon", "contract", "DoD", "army", "navy", "air force",
        "hypersonic", "fighter jet", "munitions",
    ],
    "Financials": [
        "bank", "banking", "interest rate", "lending", "mortgage", "fintech",
        "insurance", "IPO", "investment bank", "hedge fund", "private equity",
        "credit", "debit", "payment", "Wall Street",
    ],
    "Healthcare": [
        "biotech", "biotechnology", "pharmaceutical", "drug", "FDA", "clinical trial", "therapy",
        "medical device", "hospital", "healthcare", "vaccine", "gene therapy",
        "surgical robot", "telemedicine",
    ],
    "Industrials": [
        "manufacturing", "automation", "robotics", "humanoid", "robot", "factory",
        "supply chain", "logistics", "construction", "infrastructure", "industrial",
    ],
    "Commodities": [
        "gold", "silver", "platinum", "palladium", "precious metals", "mining",
        "copper", "lithium", "rare earth", "commodity", "futures",
    ],
    "Macro / Economy": [
        "Federal Reserve", "Fed", "interest rate", "inflation", "CPI", "GDP",
        "employment", "unemployment", "jobs report", "treasury", "yield curve",
        "recession", "monetary policy", "fiscal policy", "tariff", "trade war",
    ],
}

TICKER_SECTOR_MAP: dict[str, str] = {
    # Technology
    "AAPL": "Technology", "MSFT": "Technology", "GOOGL": "Technology",
    "GOOG": "Technology", "AMZN": "Technology", "META": "Technology",
    "NVDA": "Technology", "AMD": "Technology", "INTC": "Technology",
    "TSM": "Technology", "AVGO": "Technology", "CRM": "Technology",
    "ORCL": "Technology", "ADBE": "Technology", "NOW": "Technology",
    "SNOW": "Technology", "PLTR": "Technology", "AI": "Technology",
    "PATH": "Technology", "DDOG": "Technology", "NET": "Technology",
    "CRWD": "Technology", "ZS": "Technology", "MDB": "Technology",
    "TSLA": "Technology",
    # Defense
    "LMT": "Defense & Aerospace", "RTX": "Defense & Aerospace",
    "NOC": "Defense & Aerospace", "GD": "Defense & Aerospace",
    "BA": "Defense & Aerospace", "LHX": "Defense & Aerospace",
    "HII": "Defense & Aerospace", "KTOS": "Defense & Aerospace",
    "RKLB": "Defense & Aerospace",
    # Energy
    "CCJ": "Energy", "LEU": "Energy", "SMR": "Energy", "OKLO": "Energy",
    "UEC": "Energy", "DNN": "Energy", "NNE": "Energy", "XOM": "Energy",
    "CVX": "Energy", "NEE": "Energy", "CEG": "Energy", "VST": "Energy",
    # Financials
    "JPM": "Financials", "BAC": "Financials", "GS": "Financials",
    "MS": "Financials", "V": "Financials", "MA": "Financials",
    "C": "Financials", "WFC": "Financials",
    # Healthcare
    "JNJ": "Healthcare", "UNH": "Healthcare", "PFE": "Healthcare",
    "ABBV": "Healthcare", "LLY": "Healthcare", "MRK": "Healthcare",
    "ISRG": "Healthcare",
    # Industrials
    "GE": "Industrials", "CAT": "Industrials", "HON": "Industrials",
    "DE": "Industrials",
    # Commodities
    "GLD": "Commodities", "SLV": "Commodities", "NEM": "Commodities",
    "GOLD": "Commodities", "AEM": "Commodities", "WPM": "Commodities",
}


def classify_sectors(text: str, tickers: list[str]) -> list[str]:
    """Classify an article into sectors based on text content and mentioned tickers."""
    sectors = set()

    # Classify by keyword matches in text
    for sector, keywords in SECTOR_KEYWORDS.items():
        for keyword in keywords:
            if contains_keyword(text, keyword):
                sectors.add(sector)
                break

    # Classify by ticker sector mapping
    for ticker in tickers:
        if ticker in TICKER_SECTOR_MAP:
            sectors.add(TICKER_SECTOR_MAP[ticker])

    return sorted(sectors)
