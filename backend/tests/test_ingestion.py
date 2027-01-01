from datetime import datetime, timedelta

from httpx import ASGITransport, AsyncClient as AppClient  # Before serve_feeds replaces it
from sqlalchemy import select

from app.core.database import get_db
from app.main import app
from app.models.article import Article
from app.models.feed import FeedHealth, RSSFeed
from app.models.theme import Theme
from app.models.ticker import Ticker
from app.services.ingestion import ingest_feeds

GOOD, BAD, HTML, LAST = (f"https://feeds.test/{n}" for n in ("good", "bad", "html", "last"))


def item(title, link, date="", summary=""):
    return (
        f"<item><title>{title}</title><link>{link}</link>"
        f"<description>{summary}</description>{date and f'<pubDate>{date}</pubDate>'}</item>"
    )


def rss(*items, encoding="utf-8"):
    return (
        f'<?xml version="1.0" encoding="{encoding}"?><rss version="2.0"><channel>'
        f"<title>Sample</title>{''.join(items)}</channel></rss>"
    ).encode(encoding)


async def add_feeds(db, *urls):
    db.add_all(RSSFeed(name=url[-4:], url=url) for url in urls)
    await db.commit()


async def articles_by_title(db):
    return {a.title: a for a in (await db.execute(select(Article))).scalars()}


async def health(db):
    return {f.url: f.health_status for f in (await db.execute(select(RSSFeed))).scalars()}


async def test_ingests_and_enriches_articles(db, serve_feeds):
    await add_feeds(db, GOOD)
    db.add(Ticker(symbol="CCJ", company_name="Cameco"))
    db.add(Theme(name="Nuclear", keywords=["uranium"]))
    await db.commit()
    serve_feeds({GOOD: rss(
        item("Cameco (CCJ) surges", "https://x.test/1", "Fri, 02 Jan 2026 10:00:00 -0500",
             "&lt;p&gt;Uranium &lt;b&gt;demand&lt;/b&gt;&lt;/p&gt;"),
        item("No date", "https://x.test/2"),
        item("x" * 600, "https://x.test/3"),
        item("Cameco (CCJ) surges", "https://x.test/1"),  # Repeated in the same feed
    )})

    assert await ingest_feeds(db) == {"feeds_processed": 1, "articles_added": 3, "errors": 0}

    articles = await articles_by_title(db)
    cameco = articles["Cameco (CCJ) surges"]
    assert cameco.published_at == datetime(2026, 1, 2, 15, 0)  # Stored as UTC
    assert cameco.summary == "Uranium demand"
    assert cameco.tickers == ["CCJ"]
    assert cameco.sectors == ["Energy"]
    assert cameco.themes == ["Nuclear"]
    assert cameco.urgency and cameco.relevance_score > 30
    assert datetime.utcnow() - articles["No date"].published_at < timedelta(minutes=1)
    assert "x" * 500 in articles
    assert await health(db) == {GOOD: FeedHealth.HEALTHY}

    # A second run adds nothing
    assert (await ingest_feeds(db))["articles_added"] == 0


async def test_reads_the_encoding_the_feed_declares(db, serve_feeds):
    await add_feeds(db, GOOD)
    serve_feeds({GOOD: rss(item("Société Générale", "https://x.test/1"), encoding="iso-8859-1")})
    await ingest_feeds(db)
    assert "Société Générale" in await articles_by_title(db)


async def test_failing_feeds_are_marked_and_do_not_stop_the_others(db, serve_feeds):
    await add_feeds(db, BAD, HTML, GOOD, LAST)
    serve_feeds({
        BAD: 503,
        HTML: b"<html><body>Sign in</body></html>",
        # The link is longer than its column, so the insert fails
        GOOD: rss(item("Too long", "https://x.test/" + "a" * 2100)),
        LAST: rss(item("Fine", "https://x.test/1")),
    })

    assert await ingest_feeds(db) == {"feeds_processed": 1, "articles_added": 1, "errors": 3}
    assert list(await articles_by_title(db)) == ["Fine"]
    assert await health(db) == {
        BAD: FeedHealth.ERROR, HTML: FeedHealth.ERROR,
        GOOD: FeedHealth.ERROR, LAST: FeedHealth.HEALTHY,
    }


async def test_api_serves_ingested_articles(db, session_factory, serve_feeds):
    await add_feeds(db, GOOD)
    serve_feeds({GOOD: rss(item("Inflation cools", "https://x.test/1", "Fri, 02 Jan 2026 15:00:00 GMT"))})

    async def test_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = test_db
    try:
        async with AppClient(
            transport=ASGITransport(app=app), base_url="http://app"
        ) as client:
            assert (await client.post("/api/ingest")).json()["articles_added"] == 1
            # This sector's name contains a slash
            response = await client.get("/api/sectors/Macro%20%2F%20Economy/news")
            assert response.status_code == 200
            [article] = response.json()["articles"]
            assert article["title"] == "Inflation cools"
            assert article["published_at"] == "2026-01-02T15:00:00Z"
            trend = await client.get("/api/sectors/Macro%20%2F%20Economy/sentiment")
            assert trend.status_code == 200
    finally:
        app.dependency_overrides.clear()
