"""
API schemas for backtest endpoints
"""
from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel, Field


class StrategyConfig(BaseModel):
    """Strategy configuration"""
    strategy_type: str = Field(..., description="Strategy type (e.g., 'dca')")
    parameters: Dict[str, Any] = Field(..., description="Strategy-specific parameters")


class BacktestRequest(BaseModel):
    """Request to run a backtest"""
    strategy: StrategyConfig
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    initial_capital: float = Field(..., gt=0, description="Initial capital")

    class Config:
        json_schema_extra = {
            "example": {
                "strategy": {
                    "strategy_type": "dca",
                    "parameters": {
                        "symbol": "AAPL",
                        "investment_amount": 1000,
                        "interval": "monthly"
                    }
                },
                "start_date": "2020-01-01",
                "end_date": "2023-12-31",
                "initial_capital": 10000
            }
        }
