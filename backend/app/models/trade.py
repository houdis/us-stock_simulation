from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class OrderSide(str, Enum):
    """Order side: buy or sell"""
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str, Enum):
    """Order status"""
    PENDING = "pending"
    FILLED = "filled"
    REJECTED = "rejected"


class Order(BaseModel):
    """Represents a trading order"""
    symbol: str
    side: OrderSide
    quantity: float = Field(gt=0)
    timestamp: datetime
    price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Trade(BaseModel):
    """Represents an executed trade"""
    symbol: str
    side: OrderSide
    quantity: float
    price: float
    timestamp: datetime
    value: float

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Position(BaseModel):
    """Represents a position in a symbol"""
    symbol: str
    quantity: float = 0.0
    average_price: float = 0.0

    @property
    def market_value(self) -> float:
        """Current market value (requires current price)"""
        return self.quantity * self.average_price

    def update_buy(self, quantity: float, price: float):
        """Update position after a buy"""
        total_cost = self.quantity * self.average_price + quantity * price
        self.quantity += quantity
        if self.quantity > 0:
            self.average_price = total_cost / self.quantity

    def update_sell(self, quantity: float):
        """Update position after a sell"""
        self.quantity -= quantity
        if self.quantity <= 0:
            self.quantity = 0
            self.average_price = 0
