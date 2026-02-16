from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TickerBase(BaseModel):
    symbol: str
    company_name: str
    sector: Optional[str] = None


class TickerCreate(TickerBase):
    pass


class TickerResponse(TickerBase):
    is_watchlisted: bool
    added_at: datetime

    class Config:
        from_attributes = True
