from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class Bar(BaseModel):
    """Represents a single price bar (OHLCV data point)"""
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class StockData(BaseModel):
    """Represents historical stock data for a symbol"""
    symbol: str
    bars: List[Bar]

    def get_bar_at(self, timestamp: datetime) -> Bar | None:
        """Get bar at specific timestamp"""
        for bar in self.bars:
            if bar.timestamp == timestamp:
                return bar
        return None

    def get_bars_between(self, start: datetime, end: datetime) -> List[Bar]:
        """Get bars between start and end dates"""
        return [bar for bar in self.bars if start <= bar.timestamp <= end]
