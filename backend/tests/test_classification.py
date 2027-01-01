import pytest

from app.services.sector_classification import classify_sectors
from app.services.theme_matching import match_themes


@pytest.mark.parametrize(
    "text, expected",
    [
        ("New AI chips ship", ["Technology"]),
        ("Pentagon orders missiles", ["Defense & Aerospace"]),
        ("Banks raise mortgage costs", ["Financials"]),
        ("The Fed watches inflation", ["Macro / Economy"]),
        ("Uranium and gold rise", ["Commodities", "Energy"]),
        # Keywords inside other words: AI, API, oil, Fed, space
        ("Bakery said capital spoiled FedEx workspaces", []),
    ],
)
def test_sectors_from_text(text, expected):
    assert classify_sectors(text, []) == expected


def test_sectors_from_tickers():
    assert classify_sectors("Shares rise", ["LLY", "JPM", "SPY"]) == ["Financials", "Healthcare"]


def test_themes_match_whole_words():
    themes = [
        {"name": "AI", "keywords": ["AI"]},
        {"name": "Nuclear", "keywords": ["small modular reactor", ""]},
    ]
    assert match_themes("Small modular reactors approved", themes) == ["Nuclear"]
    assert match_themes("The chairman said so", themes) == []
    assert match_themes("An AI lab", themes) == ["AI"]
