"""Ingestion trigger API endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.ingestion import ingest_feeds

router = APIRouter(prefix="/api/ingest", tags=["ingestion"])


@router.post("")
async def trigger_ingestion(db: AsyncSession = Depends(get_db)):
    """Manually trigger feed ingestion."""
    stats = await ingest_feeds(db)
    return {"status": "completed", **stats}
