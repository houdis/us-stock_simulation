"""
Performance metrics calculation module
"""
import numpy as np
from typing import List
from ..models.backtest import PerformanceMetrics, EquityPoint
from ..models.trade import Trade, OrderSide


class MetricsCalculator:
    """Calculates performance metrics for backtests"""

    def calculate_metrics(
        self,
        equity_curve: List[EquityPoint],
        trades: List[Trade],
        initial_capital: float
    ) -> PerformanceMetrics:
        """
        Calculate all performance metrics

        Args:
            equity_curve: List of equity points over time
            trades: List of executed trades
            initial_capital: Starting capital

        Returns:
            PerformanceMetrics object
        """
        if not equity_curve:
            raise ValueError("Equity curve is empty")

        # Extract values for calculations
        values = [point.value for point in equity_curve]
        final_value = values[-1]

        # Calculate returns
        total_return = (final_value - initial_capital) / initial_capital
        annualized_return = self._calculate_annualized_return(equity_curve, initial_capital)

        # Calculate risk metrics
        max_drawdown = self._calculate_max_drawdown(values)
        volatility = self._calculate_volatility(values)
        sharpe_ratio = self._calculate_sharpe_ratio(values, annualized_return, volatility)

        # Calculate trade statistics
        trade_stats = self._calculate_trade_statistics(trades)

        return PerformanceMetrics(
            total_return=total_return,
            annualized_return=annualized_return,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            volatility=volatility,
            total_trades=trade_stats['total'],
            winning_trades=trade_stats['winning'],
            losing_trades=trade_stats['losing'],
            win_rate=trade_stats['win_rate'],
            final_value=final_value,
            initial_capital=initial_capital
        )

    def _calculate_annualized_return(
        self,
        equity_curve: List[EquityPoint],
        initial_capital: float
    ) -> float:
        """Calculate annualized return"""
        if len(equity_curve) < 2:
            return 0.0

        # Calculate number of years
        start_date = equity_curve[0].timestamp
        end_date = equity_curve[-1].timestamp
        years = (end_date - start_date).days / 365.25

        if years <= 0:
            return 0.0

        # Calculate annualized return
        final_value = equity_curve[-1].value
        total_return = (final_value / initial_capital) - 1

        # Compound annual growth rate (CAGR)
        annualized = (1 + total_return) ** (1 / years) - 1

        return annualized

    def _calculate_max_drawdown(self, values: List[float]) -> float:
        """
        Calculate maximum drawdown

        Args:
            values: List of portfolio values

        Returns:
            Maximum drawdown as a negative percentage
        """
        if not values:
            return 0.0

        peak = values[0]
        max_dd = 0.0

        for value in values:
            if value > peak:
                peak = value

            drawdown = (value - peak) / peak
            if drawdown < max_dd:
                max_dd = drawdown

        return max_dd

    def _calculate_volatility(self, values: List[float]) -> float:
        """
        Calculate annualized volatility (standard deviation of returns)

        Args:
            values: List of portfolio values

        Returns:
            Annualized volatility
        """
        if len(values) < 2:
            return 0.0

        # Calculate daily returns
        returns = []
        for i in range(1, len(values)):
            ret = (values[i] - values[i-1]) / values[i-1]
            returns.append(ret)

        if not returns:
            return 0.0

        # Calculate standard deviation and annualize
        std_dev = np.std(returns, ddof=1)
        annualized_vol = std_dev * np.sqrt(252)  # 252 trading days per year

        return annualized_vol

    def _calculate_sharpe_ratio(
        self,
        values: List[float],
        annualized_return: float,
        volatility: float,
        risk_free_rate: float = 0.02
    ) -> float:
        """
        Calculate Sharpe ratio

        Args:
            values: List of portfolio values
            annualized_return: Annualized return
            volatility: Annualized volatility
            risk_free_rate: Risk-free rate (default 2%)

        Returns:
            Sharpe ratio
        """
        if volatility == 0:
            return 0.0

        excess_return = annualized_return - risk_free_rate
        sharpe = excess_return / volatility

        return sharpe

    def _calculate_trade_statistics(self, trades: List[Trade]) -> dict:
        """
        Calculate trade statistics

        Args:
            trades: List of trades

        Returns:
            Dict with trade statistics
        """
        if not trades:
            return {
                'total': 0,
                'winning': 0,
                'losing': 0,
                'win_rate': 0.0
            }

        # Group trades by symbol to calculate P&L
        positions = {}
        winning = 0
        losing = 0

        for trade in trades:
            symbol = trade.symbol

            if symbol not in positions:
                positions[symbol] = {'quantity': 0, 'cost_basis': 0, 'realized_pnl': 0}

            if trade.side == OrderSide.BUY:
                # Add to position
                positions[symbol]['cost_basis'] += trade.value
                positions[symbol]['quantity'] += trade.quantity
            elif trade.side == OrderSide.SELL:
                # Realize P&L
                avg_cost = positions[symbol]['cost_basis'] / positions[symbol]['quantity'] if positions[symbol]['quantity'] > 0 else 0
                pnl = (trade.price - avg_cost) * trade.quantity

                if pnl > 0:
                    winning += 1
                elif pnl < 0:
                    losing += 1

                # Update position
                positions[symbol]['quantity'] -= trade.quantity
                positions[symbol]['cost_basis'] -= avg_cost * trade.quantity

        total_trades = len([t for t in trades if t.side == OrderSide.BUY])
        win_rate = winning / (winning + losing) if (winning + losing) > 0 else 0.0

        return {
            'total': total_trades,
            'winning': winning,
            'losing': losing,
            'win_rate': win_rate
        }
