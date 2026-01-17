"""
Portfolio management module
"""
from datetime import datetime
from typing import Dict, List
from ..models.trade import Order, Trade, Position, OrderSide, OrderStatus


class Portfolio:
    """Manages portfolio state including cash and positions"""

    def __init__(self, initial_capital: float):
        """
        Initialize portfolio

        Args:
            initial_capital: Starting cash amount
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []
        self.orders: List[Order] = []

    def buy(self, symbol: str, quantity: float, price: float, timestamp: datetime) -> Trade | None:
        """
        Execute a buy order

        Args:
            symbol: Stock symbol
            quantity: Number of shares to buy
            price: Price per share
            timestamp: Execution timestamp

        Returns:
            Trade object if successful, None if insufficient cash
        """
        cost = quantity * price

        if cost > self.cash:
            # Insufficient funds
            order = Order(
                symbol=symbol,
                side=OrderSide.BUY,
                quantity=quantity,
                timestamp=timestamp,
                price=price,
                status=OrderStatus.REJECTED
            )
            self.orders.append(order)
            return None

        # Update cash
        self.cash -= cost

        # Update position
        if symbol not in self.positions:
            self.positions[symbol] = Position(symbol=symbol)

        self.positions[symbol].update_buy(quantity, price)

        # Record trade
        trade = Trade(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=quantity,
            price=price,
            timestamp=timestamp,
            value=cost
        )
        self.trades.append(trade)

        # Record order
        order = Order(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=quantity,
            timestamp=timestamp,
            price=price,
            status=OrderStatus.FILLED
        )
        self.orders.append(order)

        return trade

    def sell(self, symbol: str, quantity: float, price: float, timestamp: datetime) -> Trade | None:
        """
        Execute a sell order

        Args:
            symbol: Stock symbol
            quantity: Number of shares to sell
            price: Price per share
            timestamp: Execution timestamp

        Returns:
            Trade object if successful, None if insufficient shares
        """
        # Check if we have the position
        if symbol not in self.positions or self.positions[symbol].quantity < quantity:
            order = Order(
                symbol=symbol,
                side=OrderSide.SELL,
                quantity=quantity,
                timestamp=timestamp,
                price=price,
                status=OrderStatus.REJECTED
            )
            self.orders.append(order)
            return None

        # Calculate proceeds
        proceeds = quantity * price

        # Update cash
        self.cash += proceeds

        # Update position
        self.positions[symbol].update_sell(quantity)

        # Remove position if fully closed
        if self.positions[symbol].quantity == 0:
            del self.positions[symbol]

        # Record trade
        trade = Trade(
            symbol=symbol,
            side=OrderSide.SELL,
            quantity=quantity,
            price=price,
            timestamp=timestamp,
            value=proceeds
        )
        self.trades.append(trade)

        # Record order
        order = Order(
            symbol=symbol,
            side=OrderSide.SELL,
            quantity=quantity,
            timestamp=timestamp,
            price=price,
            status=OrderStatus.FILLED
        )
        self.orders.append(order)

        return trade

    def get_position_value(self, symbol: str, current_price: float) -> float:
        """Get current market value of a position"""
        if symbol not in self.positions:
            return 0.0
        return self.positions[symbol].quantity * current_price

    def get_total_value(self, current_prices: Dict[str, float]) -> float:
        """
        Get total portfolio value

        Args:
            current_prices: Dict mapping symbols to current prices

        Returns:
            Total value (cash + positions)
        """
        positions_value = sum(
            self.get_position_value(symbol, current_prices.get(symbol, 0))
            for symbol in self.positions
        )
        return self.cash + positions_value

    def get_position(self, symbol: str) -> Position | None:
        """Get position for a symbol"""
        return self.positions.get(symbol)

    def get_all_positions(self) -> Dict[str, Position]:
        """Get all positions"""
        return self.positions.copy()

    def get_trades(self) -> List[Trade]:
        """Get all trades"""
        return self.trades.copy()
