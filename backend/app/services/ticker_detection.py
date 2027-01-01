import re

# Common US stock tickers and their company names
# This is a starter set - in production, this would be loaded from a database or API
KNOWN_TICKERS: dict[str, str] = {
    # Tech / AI
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corporation",
    "GOOGL": "Alphabet Inc.",
    "GOOG": "Alphabet Inc.",
    "AMZN": "Amazon.com Inc.",
    "META": "Meta Platforms Inc.",
    "NVDA": "NVIDIA Corporation",
    "AMD": "Advanced Micro Devices",
    "INTC": "Intel Corporation",
    "TSM": "Taiwan Semiconductor",
    "AVGO": "Broadcom Inc.",
    "CRM": "Salesforce Inc.",
    "ORCL": "Oracle Corporation",
    "ADBE": "Adobe Inc.",
    "NOW": "ServiceNow Inc.",
    "SNOW": "Snowflake Inc.",
    "PLTR": "Palantir Technologies",
    "AI": "C3.ai Inc.",
    "PATH": "UiPath Inc.",
    "DDOG": "Datadog Inc.",
    "NET": "Cloudflare Inc.",
    "CRWD": "CrowdStrike Holdings",
    "ZS": "Zscaler Inc.",
    "MDB": "MongoDB Inc.",
    "TSLA": "Tesla Inc.",
    # Defense
    "LMT": "Lockheed Martin",
    "RTX": "RTX Corporation",
    "NOC": "Northrop Grumman",
    "GD": "General Dynamics",
    "BA": "Boeing Company",
    "LHX": "L3Harris Technologies",
    "HII": "Huntington Ingalls",
    "KTOS": "Kratos Defense",
    "RKLB": "Rocket Lab USA",
    "PLTR": "Palantir Technologies",
    # Energy / Nuclear
    "CCJ": "Cameco Corporation",
    "LEU": "Centrus Energy",
    "SMR": "NuScale Power",
    "OKLO": "Oklo Inc.",
    "UEC": "Uranium Energy Corp",
    "DNN": "Denison Mines",
    "NNE": "Nano Nuclear Energy",
    "XOM": "Exxon Mobil",
    "CVX": "Chevron Corporation",
    "NEE": "NextEra Energy",
    "CEG": "Constellation Energy",
    "VST": "Vistra Corp",
    # Financials
    "JPM": "JPMorgan Chase",
    "BAC": "Bank of America",
    "GS": "Goldman Sachs",
    "MS": "Morgan Stanley",
    "V": "Visa Inc.",
    "MA": "Mastercard Inc.",
    "BRK.B": "Berkshire Hathaway",
    "C": "Citigroup Inc.",
    "WFC": "Wells Fargo",
    # Healthcare
    "JNJ": "Johnson & Johnson",
    "UNH": "UnitedHealth Group",
    "PFE": "Pfizer Inc.",
    "ABBV": "AbbVie Inc.",
    "LLY": "Eli Lilly",
    "MRK": "Merck & Co.",
    "ISRG": "Intuitive Surgical",
    # Industrials / Robotics
    "GE": "GE Aerospace",
    "CAT": "Caterpillar Inc.",
    "HON": "Honeywell International",
    "DE": "Deere & Company",
    "FIGR": "Figure Robotics",
    # Precious Metals
    "GLD": "SPDR Gold Trust",
    "SLV": "iShares Silver Trust",
    "NEM": "Newmont Corporation",
    "GOLD": "Barrick Gold",
    "AEM": "Agnico Eagle Mines",
    "WPM": "Wheaton Precious Metals",
    # ETFs
    "SPY": "SPDR S&P 500 ETF",
    "QQQ": "Invesco QQQ Trust",
    "IWM": "iShares Russell 2000",
    "XLF": "Financial Select SPDR",
    "XLE": "Energy Select SPDR",
    "XLK": "Technology Select SPDR",
    "ARKK": "ARK Innovation ETF",
    "SOXL": "Direxion Semiconductor Bull",
    "URA": "Global X Uranium ETF",
    "ITA": "iShares US Aerospace & Defense",
}

# Cashtag pattern: $TICKER
CASHTAG_PATTERN = re.compile(r'\$([A-Z]{1,5}(?:\.[A-Z])?)\b')

# Ticker in text pattern (more conservative - requires context)
TICKER_IN_PARENS = re.compile(r'\(([A-Z]{1,5}(?:\.[A-Z])?)\)')


def detect_tickers(text: str) -> list[str]:
    """Detect stock tickers mentioned in text."""
    found = set()

    # Find cashtag mentions ($AAPL, $NVDA, etc.)
    for match in CASHTAG_PATTERN.finditer(text):
        ticker = match.group(1)
        if ticker in KNOWN_TICKERS:
            found.add(ticker)

    # Find tickers in parentheses (NVDA), (AAPL)
    for match in TICKER_IN_PARENS.finditer(text):
        ticker = match.group(1)
        if ticker in KNOWN_TICKERS:
            found.add(ticker)

    # Check for known ticker mentions as standalone words
    words = set(re.findall(r'\b([A-Z]{2,5}(?:\.[A-Z])?)\b', text))
    for word in words:
        if word in KNOWN_TICKERS and len(word) >= 3:
            found.add(word)

    return sorted(found)


def get_company_name(ticker: str) -> str:
    """Get company name for a ticker symbol."""
    return KNOWN_TICKERS.get(ticker, ticker)
