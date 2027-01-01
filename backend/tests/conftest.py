"""Fixtures. The database tests need PostgreSQL and use a database of their own."""

import os
from functools import partial

import asyncpg
import httpx
import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.database import Base
from app.models import article, feed, theme, ticker  # noqa: F401  (registers the tables)
from app.services import feed_fetcher

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://marketpulse:marketpulse@localhost:5432/marketpulse_test",
)


async def _create_database_if_missing() -> None:
    url = make_url(TEST_DATABASE_URL)
    # The fixture drops every table, so never point it at a real database
    assert url.database.endswith("_test"), "TEST_DATABASE_URL must name a *_test database"
    conn = await asyncpg.connect(
        host=url.host, port=url.port, user=url.username, password=url.password,
        database="postgres",
    )
    try:
        if not await conn.fetchval("SELECT 1 FROM pg_database WHERE datname = $1", url.database):
            await conn.execute(f'CREATE DATABASE "{url.database}"')
    finally:
        await conn.close()


@pytest.fixture
async def session_factory():
    await _create_database_if_missing()
    engine = create_async_engine(TEST_DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


@pytest.fixture
async def db(session_factory):
    async with session_factory() as session:
        yield session


@pytest.fixture
def serve_feeds(monkeypatch):
    """Answer feed requests from a dict of URL to body (bytes) or HTTP status (int)."""

    def serve(responses: dict):
        def handle(request: httpx.Request) -> httpx.Response:
            answer = responses[str(request.url)]
            if isinstance(answer, int):
                return httpx.Response(answer)
            return httpx.Response(200, content=answer)

        client = partial(httpx.AsyncClient, transport=httpx.MockTransport(handle))
        monkeypatch.setattr(feed_fetcher.httpx, "AsyncClient", client)

    return serve
