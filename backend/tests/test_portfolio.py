"""
Tests for portfolio module
"""
import pytest
from datetime import datetime
from app.core.portfolio import Portfolio


def test_portfolio_initialization():
    """Test portfolio initialization"""
    portfolio = Portfolio(initial_capital=10000)
    assert portfolio.cash == 10000
    assert portfolio.initial_capital == 10000
    assert len(portfolio.positions) == 0
    assert len(portfolio.trades) == 0


def test_buy_success():
    """Test successful buy order"""
    portfolio = Portfolio(initial_capital=10000)
    timestamp = datetime(2023, 1, 1)

    trade = portfolio.buy('AAPL', 10, 150, timestamp)

    assert trade is not None
    assert trade.symbol == 'AAPL'
    assert trade.quantity == 10
    assert trade.price == 150
    assert portfolio.cash == 8500  # 10000 - 1500
    assert 'AAPL' in portfolio.positions
    assert portfolio.positions['AAPL'].quantity == 10


def test_buy_insufficient_funds():
    """Test buy order with insufficient funds"""
    portfolio = Portfolio(initial_capital=1000)
    timestamp = datetime(2023, 1, 1)

    trade = portfolio.buy('AAPL', 10, 150, timestamp)

    assert trade is None
    assert portfolio.cash == 1000
    assert 'AAPL' not in portfolio.positions


def test_sell_success():
    """Test successful sell order"""
    portfolio = Portfolio(initial_capital=10000)
    timestamp = datetime(2023, 1, 1)

    # Buy first
    portfolio.buy('AAPL', 10, 150, timestamp)

    # Then sell
    trade = portfolio.sell('AAPL', 5, 160, timestamp)

    assert trade is not None
    assert trade.quantity == 5
    assert trade.price == 160
    assert portfolio.cash == 9300  # 8500 + 800
    assert portfolio.positions['AAPL'].quantity == 5


def test_sell_insufficient_shares():
    """Test sell order with insufficient shares"""
    portfolio = Portfolio(initial_capital=10000)
    timestamp = datetime(2023, 1, 1)

    trade = portfolio.sell('AAPL', 10, 150, timestamp)

    assert trade is None
    assert portfolio.cash == 10000


def test_get_total_value():
    """Test total portfolio value calculation"""
    portfolio = Portfolio(initial_capital=10000)
    timestamp = datetime(2023, 1, 1)

    portfolio.buy('AAPL', 10, 150, timestamp)
    portfolio.buy('MSFT', 5, 200, timestamp)

    current_prices = {'AAPL': 160, 'MSFT': 210}
    total_value = portfolio.get_total_value(current_prices)

    # Cash: 10000 - 1500 - 1000 = 7500
    # Positions: 10 * 160 + 5 * 210 = 1600 + 1050 = 2650
    # Total: 7500 + 2650 = 10150
    assert total_value == 10150
