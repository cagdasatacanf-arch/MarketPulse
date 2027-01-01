"""MarketPulse - Investment News Aggregator API."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db, async_session
from app.api import news, watchlist, themes, sectors, feeds, ingest, settings as settings_api
from app.services.seed import seed_default_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and seed default data on startup."""
    logger.info("Starting MarketPulse...")
    await init_db()
    async with async_session() as db:
        await seed_default_data(db)
    logger.info("MarketPulse ready.")
    yield
    logger.info("Shutting down MarketPulse...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Investment news aggregation and research dashboard",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(news.router)
app.include_router(watchlist.router)
app.include_router(themes.router)
app.include_router(sectors.router)
app.include_router(feeds.router)
app.include_router(ingest.router)
app.include_router(settings_api.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "app": settings.APP_NAME, "version": settings.APP_VERSION}
