from typing import Optional

from pydantic import BaseModel

from app.schemas.types import UTCDatetime


class TickerBase(BaseModel):
    symbol: str
    company_name: str
    sector: Optional[str] = None


class TickerCreate(TickerBase):
    pass


class TickerResponse(TickerBase):
    is_watchlisted: bool
    added_at: UTCDatetime

    class Config:
        from_attributes = True
