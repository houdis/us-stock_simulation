"""
Dollar-Cost Averaging (DCA) strategy
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class DCAStrategy(BaseStrategy):
    """
    Dollar-Cost Averaging strategy

    Invests a fixed amount at regular intervals (daily, weekly, or monthly)
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize DCA strategy

        Required parameters:
            - symbol: Stock symbol to invest in
            - investment_amount: Amount to invest each period
            - interval: Investment interval ('daily', 'weekly', 'monthly')
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.investment_amount = parameters['investment_amount']
        self.interval = parameters['interval']
        self.last_purchase_date: datetime | None = None

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """Validate DCA parameters"""
        if self.investment_amount <= 0:
            raise ValueError("investment_amount must be positive")

        if self.interval not in ['daily', 'weekly', 'monthly']:
            raise ValueError("interval must be 'daily', 'weekly', or 'monthly'")

        return True

    def should_invest(self, current_date: datetime) -> bool:
        """
        Check if we should invest on this date

        Args:
            current_date: Current date

        Returns:
            True if we should invest
        """
        if self.last_purchase_date is None:
            return True

        days_since_last = (current_date - self.last_purchase_date).days

        if self.interval == 'daily':
            return days_since_last >= 1
        elif self.interval == 'weekly':
            return days_since_last >= 7
        elif self.interval == 'monthly':
            # Check if we're in a new month
            return (current_date.year > self.last_purchase_date.year or
                    current_date.month > self.last_purchase_date.month)

        return False

    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        Generate buy orders based on DCA schedule

        Args:
            timestamp: Current timestamp
            bars: Current market data

        Returns:
            List of orders (single buy order if it's time to invest)
        """
        orders = []

        # Check if our symbol has data
        if self.symbol not in bars:
            return orders

        # Check if we should invest
        if not self.should_invest(timestamp):
            return orders

        # Get current price (use close price)
        current_bar = bars[self.symbol]
        price = current_bar.close

        # Calculate quantity to buy (fractional shares allowed)
        quantity = self.investment_amount / price

        # Create buy order
        order = Order(
            symbol=self.symbol,
            side=OrderSide.BUY,
            quantity=quantity,
            timestamp=timestamp,
            price=price
        )
        orders.append(order)

        # Update last purchase date
        self.last_purchase_date = timestamp

        return orders

    def get_description(self) -> str:
        """Get strategy description"""
        return f"DCA: ${self.investment_amount} {self.interval} into {self.symbol}"
