from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime

from app.core.database import Base


class Ticker(Base):
    __tablename__ = "tickers"

    symbol = Column(String(10), primary_key=True)
    company_name = Column(String(200), nullable=False)
    sector = Column(String(100), nullable=True)
    is_watchlisted = Column(Boolean, default=True)
    added_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Ticker {self.symbol}>"
