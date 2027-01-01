import pytest

from app.services.ticker_detection import detect_tickers


@pytest.mark.parametrize(
    "text, expected",
    [
        ("$NVDA and $V rise", ["NVDA", "V"]),
        ("Boeing (BA) wins an order", ["BA"]),
        ("Nvidia (NASDAQ: NVDA) climbs", ["NVDA"]),
        ("Berkshire ($BRK.B) buys more", ["BRK.B"]),
        ("TSLA, AAPL and TSLA again", ["AAPL", "TSLA"]),
        # One and two letter symbols are ordinary words unless marked as tickers
        ("AI spending at GE", []),
        ("$ZZZZ is not a known ticker", []),
        ("nvda in lower case", []),
        ("", []),
    ],
)
def test_detect_tickers(text, expected):
    assert detect_tickers(text) == expected
