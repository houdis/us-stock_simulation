from datetime import datetime
from typing import List, Dict, Optional
from pydantic import BaseModel
from .trade import Trade


class PerformanceMetrics(BaseModel):
    """Performance metrics for a backtest"""
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe_ratio: float
    volatility: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    final_value: float
    initial_capital: float


class EquityPoint(BaseModel):
    """Single point in equity curve"""
    timestamp: datetime
    value: float

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class BacktestResult(BaseModel):
    """Complete backtest results"""
    success: bool
    metrics: Optional[PerformanceMetrics] = None
    equity_curve: List[EquityPoint]
    trades: List[Trade]
    error: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
