"""Watchlist API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.ticker import Ticker
from app.schemas.ticker import TickerCreate, TickerResponse

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@router.get("", response_model=list[TickerResponse])
async def get_watchlist(db: AsyncSession = Depends(get_db)):
    """Get all watchlisted tickers."""
    result = await db.execute(
        select(Ticker).where(Ticker.is_watchlisted == True).order_by(Ticker.symbol)
    )
    tickers = result.scalars().all()
    return [TickerResponse.model_validate(t) for t in tickers]


@router.post("", response_model=TickerResponse, status_code=201)
async def add_to_watchlist(ticker: TickerCreate, db: AsyncSession = Depends(get_db)):
    """Add a ticker to the watchlist."""
    # Check if already exists
    result = await db.execute(select(Ticker).where(Ticker.symbol == ticker.symbol.upper()))
    existing = result.scalar_one_or_none()

    if existing:
        if existing.is_watchlisted:
            raise HTTPException(status_code=409, detail=f"{ticker.symbol} is already on the watchlist")
        existing.is_watchlisted = True
        existing.company_name = ticker.company_name
        existing.sector = ticker.sector
        await db.commit()
        await db.refresh(existing)
        return TickerResponse.model_validate(existing)

    new_ticker = Ticker(
        symbol=ticker.symbol.upper(),
        company_name=ticker.company_name,
        sector=ticker.sector,
        is_watchlisted=True,
    )
    db.add(new_ticker)
    await db.commit()
    await db.refresh(new_ticker)
    return TickerResponse.model_validate(new_ticker)


@router.delete("/{symbol}", status_code=204)
async def remove_from_watchlist(symbol: str, db: AsyncSession = Depends(get_db)):
    """Remove a ticker from the watchlist."""
    result = await db.execute(select(Ticker).where(Ticker.symbol == symbol.upper()))
    ticker = result.scalar_one_or_none()

    if not ticker:
        raise HTTPException(status_code=404, detail=f"Ticker {symbol} not found")

    ticker.is_watchlisted = False
    await db.commit()
