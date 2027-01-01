from datetime import datetime, timedelta

import pytest

from app.services.relevance_scoring import compute_relevance_score, detect_urgency


def score(**changes):
    article = {
        "tickers": [], "sectors": [], "themes": [], "source": "Unknown",
        "published_at": datetime.utcnow() - timedelta(days=365), "urgency": False,
        "watchlist_tickers": {"NVDA", "MSFT"}, "active_themes": [], "has_summary": False,
    }
    return compute_relevance_score(**{**article, **changes})


def test_each_component_adds_its_weight():
    base = score()
    assert base == pytest.approx(3.33)  # Lowest source tier only
    assert score(tickers=["NVDA"]) - base == pytest.approx(15)
    assert score(tickers=["NVDA", "MSFT"]) - base == pytest.approx(30)
    assert score(tickers=["AAPL"]) == base
    assert score(sectors=["Energy"]) - base == pytest.approx(5)
    assert score(themes=["Nuclear"]) - base == pytest.approx(10)
    assert score(source="Reuters") == pytest.approx(10)
    assert score(has_summary=True) - base == pytest.approx(5)
    assert score(urgency=True) - base == pytest.approx(5)


def test_recency_decays():
    now = datetime.utcnow()
    fresh, older = score(published_at=now), score(published_at=now - timedelta(hours=14))
    assert fresh - score() == pytest.approx(15, abs=0.05)
    assert older - score() == pytest.approx(7.45, abs=0.05)
    # A feed's clock can be ahead
    assert score(published_at=now + timedelta(hours=3)) == pytest.approx(fresh, abs=0.05)


def test_score_reaches_but_does_not_pass_100():
    assert score(
        tickers=["NVDA", "MSFT"], sectors=["a", "b", "c", "d"], themes=["a", "b", "c"],
        source="Reuters", published_at=datetime.utcnow(), urgency=True, has_summary=True,
    ) == pytest.approx(100, abs=0.05)


@pytest.mark.parametrize(
    "title, reason",
    [
        ("Acme beats estimates", "Earnings surprise"),
        ("FDA rejects new drug", "FDA decision"),
        ("Two banks announce mergers", "M&A announcement"),
        ("Acme CEO resigns", "Executive departure"),
        ("Acme CEO departure confirmed", "Executive departure"),
        ("Shares plunged after the report", "Significant price movement"),
        ("Breaking: markets closed", "Breaking news"),
        ("War begins", "Geopolitical event"),
        # "war" and "tank" inside other words
        ("Software firm moves toward an award for tankers", None),
    ],
)
def test_detect_urgency(title, reason):
    assert detect_urgency(title, "") == (reason is not None, reason)
