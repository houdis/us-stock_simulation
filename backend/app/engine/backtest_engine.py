"""
Backtest engine for running strategy simulations
"""
from datetime import datetime
from typing import Dict, List
from ..core.portfolio import Portfolio
from ..core.data_loader import DataLoader
from ..strategies.base import BaseStrategy
from ..models.market_data import Bar, StockData
from ..models.backtest import BacktestResult, EquityPoint
from ..core.metrics import MetricsCalculator


class BacktestEngine:
    """Engine for running backtests"""

    def __init__(self, data_loader: DataLoader):
        """
        Initialize backtest engine

        Args:
            data_loader: DataLoader instance
        """
        self.data_loader = data_loader

    def run(
        self,
        strategy: BaseStrategy,
        symbols: List[str],
        start_date: datetime,
        end_date: datetime,
        initial_capital: float
    ) -> BacktestResult:
        """
        Run a backtest

        Args:
            strategy: Trading strategy to test
            symbols: List of symbols to load data for
            start_date: Backtest start date
            end_date: Backtest end date
            initial_capital: Starting capital

        Returns:
            BacktestResult containing metrics and equity curve
        """
        try:
            # Load data for all symbols
            stock_data_map: Dict[str, StockData] = {}
            for symbol in symbols:
                stock_data = self.data_loader.load_stock_data(symbol, start_date, end_date)
                stock_data_map[symbol] = stock_data

            # Get all unique timestamps and sort them
            all_timestamps = set()
            for stock_data in stock_data_map.values():
                all_timestamps.update(bar.timestamp for bar in stock_data.bars)
            sorted_timestamps = sorted(all_timestamps)

            if not sorted_timestamps:
                raise ValueError("No data available for the specified date range")

            # Initialize portfolio
            portfolio = Portfolio(initial_capital)

            # Track equity over time
            equity_curve: List[EquityPoint] = []

            # Run backtest loop
            for timestamp in sorted_timestamps:
                # Get current bars for all symbols
                current_bars: Dict[str, Bar] = {}
                for symbol, stock_data in stock_data_map.items():
                    bar = stock_data.get_bar_at(timestamp)
                    if bar:
                        current_bars[symbol] = bar

                # Get orders from strategy
                orders = strategy.on_data(timestamp, current_bars)

                # Execute orders
                for order in orders:
                    price = order.price or current_bars[order.symbol].close

                    if order.side.value == 'buy':
                        # quantity == 1은 전액 매수 시그널
                        if order.quantity == 1:
                            # 현금의 95%로 매수 (수수료 여유)
                            available_cash = portfolio.cash * 0.95
                            quantity = available_cash / price
                        else:
                            quantity = order.quantity

                        portfolio.buy(
                            order.symbol,
                            quantity,
                            price,
                            timestamp
                        )
                    elif order.side.value == 'sell':
                        # quantity >= 999999는 전량 매도 시그널
                        if order.quantity >= 999999:
                            position = portfolio.get_position(order.symbol)
                            if position:
                                quantity = position.quantity
                            else:
                                quantity = 0
                        else:
                            quantity = order.quantity

                        if quantity > 0:
                            portfolio.sell(
                                order.symbol,
                                quantity,
                                price,
                                timestamp
                            )

                # Calculate current portfolio value
                current_prices = {symbol: bar.close for symbol, bar in current_bars.items()}
                total_value = portfolio.get_total_value(current_prices)

                # Record equity point
                equity_curve.append(EquityPoint(timestamp=timestamp, value=total_value))

            # Calculate metrics
            metrics_calculator = MetricsCalculator()
            metrics = metrics_calculator.calculate_metrics(
                equity_curve=equity_curve,
                trades=portfolio.get_trades(),
                initial_capital=initial_capital
            )

            # Return result
            return BacktestResult(
                success=True,
                metrics=metrics,
                equity_curve=equity_curve,
                trades=portfolio.get_trades(),
                error=None
            )

        except Exception as e:
            # Return error result
            return BacktestResult(
                success=False,
                metrics=None,
                equity_curve=[],
                trades=[],
                error=str(e)
            )
