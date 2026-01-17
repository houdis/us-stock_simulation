"""
Tests for DCA strategy
"""
import pytest
from datetime import datetime
from app.strategies.dca import DCAStrategy
from app.models.market_data import Bar


def test_dca_initialization():
    """Test DCA strategy initialization"""
    params = {
        'symbol': 'AAPL',
        'investment_amount': 1000,
        'interval': 'monthly'
    }
    strategy = DCAStrategy(params)

    assert strategy.symbol == 'AAPL'
    assert strategy.investment_amount == 1000
    assert strategy.interval == 'monthly'


def test_dca_invalid_parameters():
    """Test DCA with invalid parameters"""
    params = {
        'symbol': 'AAPL',
        'investment_amount': -100,
        'interval': 'monthly'
    }

    with pytest.raises(ValueError):
        DCAStrategy(params)


def test_dca_first_purchase():
    """Test first purchase generates order"""
    params = {
        'symbol': 'AAPL',
        'investment_amount': 1000,
        'interval': 'monthly'
    }
    strategy = DCAStrategy(params)

    bar = Bar(
        timestamp=datetime(2023, 1, 1),
        open=150,
        high=152,
        low=149,
        close=151,
        volume=1000000
    )
    bars = {'AAPL': bar}

    orders = strategy.on_data(datetime(2023, 1, 1), bars)

    assert len(orders) == 1
    assert orders[0].symbol == 'AAPL'
    assert orders[0].quantity == pytest.approx(1000 / 151, rel=1e-5)


def test_dca_monthly_interval():
    """Test monthly investment interval"""
    params = {
        'symbol': 'AAPL',
        'investment_amount': 1000,
        'interval': 'monthly'
    }
    strategy = DCAStrategy(params)

    bar = Bar(
        timestamp=datetime(2023, 1, 1),
        open=150,
        high=152,
        low=149,
        close=151,
        volume=1000000
    )
    bars = {'AAPL': bar}

    # First purchase
    orders1 = strategy.on_data(datetime(2023, 1, 1), bars)
    assert len(orders1) == 1

    # Same month - no purchase
    orders2 = strategy.on_data(datetime(2023, 1, 15), bars)
    assert len(orders2) == 0

    # Next month - should purchase
    orders3 = strategy.on_data(datetime(2023, 2, 1), bars)
    assert len(orders3) == 1
