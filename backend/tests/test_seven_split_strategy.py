"""
Tests for Seven Split strategy
"""
import pytest
from datetime import datetime
from app.strategies.seven_split import SevenSplitStrategy
from app.models.market_data import Bar
from app.models.trade import OrderSide


def test_seven_split_initialization():
    """Test strategy initialization"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    assert strategy.symbol == 'AAPL'
    assert strategy.initial_position_pct == 0.05
    assert strategy.drop_threshold == 0.03
    assert strategy.account1_target == 0.10
    assert len(strategy.accounts) == 7
    assert all(acc['shares'] == 0.0 for acc in strategy.accounts)


def test_seven_split_invalid_parameters():
    """Test parameter validation"""
    # Invalid initial position percentage
    with pytest.raises(ValueError):
        SevenSplitStrategy({
            'symbol': 'AAPL',
            'initial_position_pct': 1.5
        })

    # Invalid drop threshold
    with pytest.raises(ValueError):
        SevenSplitStrategy({
            'symbol': 'AAPL',
            'drop_threshold': -0.03
        })


def test_seven_split_first_buy():
    """Test first buy in Account 1"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    # First day - should buy in Account 1
    timestamp = datetime(2020, 1, 1)
    bars = {
        'AAPL': Bar(
            timestamp=timestamp,
            open=100.0,
            high=102.0,
            low=99.0,
            close=101.0,
            volume=1000000
        )
    }

    orders = strategy.on_data(timestamp, bars)

    assert len(orders) == 1
    assert orders[0].side == OrderSide.BUY
    assert orders[0].symbol == 'AAPL'
    assert strategy.accounts[0]['shares'] > 0
    assert strategy.accounts[0]['avg_price'] == 101.0


def test_seven_split_second_buy_after_drop():
    """Test second buy in Account 2 after 3% drop"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    # First buy at $100
    timestamp1 = datetime(2020, 1, 1)
    bars1 = {
        'AAPL': Bar(
            timestamp=timestamp1,
            open=100.0, high=102.0, low=99.0, close=100.0, volume=1000000
        )
    }
    orders1 = strategy.on_data(timestamp1, bars1)
    assert len(orders1) == 1
    assert strategy.accounts[0]['shares'] > 0

    # Price drops to $96 (4% drop) - should trigger Account 2 buy
    timestamp2 = datetime(2020, 1, 2)
    bars2 = {
        'AAPL': Bar(
            timestamp=timestamp2,
            open=97.0, high=98.0, low=95.0, close=96.0, volume=1000000
        )
    }
    orders2 = strategy.on_data(timestamp2, bars2)

    assert len(orders2) == 1
    assert orders2[0].side == OrderSide.BUY
    assert strategy.accounts[1]['shares'] > 0
    assert strategy.accounts[1]['avg_price'] == 96.0


def test_seven_split_sell_account2():
    """Test selling Account 2 when price rebounds"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    # First buy at $100
    timestamp1 = datetime(2020, 1, 1)
    bars1 = {
        'AAPL': Bar(
            timestamp=timestamp1,
            open=100.0, high=102.0, low=99.0, close=100.0, volume=1000000
        )
    }
    strategy.on_data(timestamp1, bars1)

    # Second buy at $96
    timestamp2 = datetime(2020, 1, 2)
    bars2 = {
        'AAPL': Bar(
            timestamp=timestamp2,
            open=97.0, high=98.0, low=95.0, close=96.0, volume=1000000
        )
    }
    strategy.on_data(timestamp2, bars2)

    # Price rebounds to $97 - should sell Account 2
    timestamp3 = datetime(2020, 1, 3)
    bars3 = {
        'AAPL': Bar(
            timestamp=timestamp3,
            open=96.0, high=98.0, low=96.0, close=97.0, volume=1000000
        )
    }
    orders3 = strategy.on_data(timestamp3, bars3)

    assert len(orders3) == 1
    assert orders3[0].side == OrderSide.SELL
    assert strategy.accounts[1]['shares'] == 0  # Account 2 cleared
    assert strategy.accounts[0]['shares'] > 0  # Account 1 still holding


def test_seven_split_sell_account1_at_target():
    """Test selling Account 1 at 10% target profit"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    # First buy at $100
    timestamp1 = datetime(2020, 1, 1)
    bars1 = {
        'AAPL': Bar(
            timestamp=timestamp1,
            open=100.0, high=102.0, low=99.0, close=100.0, volume=1000000
        )
    }
    strategy.on_data(timestamp1, bars1)

    # Price rises to $110 (10% profit) - should sell Account 1
    timestamp2 = datetime(2020, 1, 2)
    bars2 = {
        'AAPL': Bar(
            timestamp=timestamp2,
            open=108.0, high=111.0, low=107.0, close=110.0, volume=1000000
        )
    }
    orders2 = strategy.on_data(timestamp2, bars2)

    assert len(orders2) == 1
    assert orders2[0].side == OrderSide.SELL
    assert strategy.accounts[0]['shares'] == 0  # Account 1 cleared


def test_seven_split_multiple_accounts():
    """Test multiple accounts buying as price keeps dropping"""
    params = {
        'symbol': 'AAPL',
        'initial_position_pct': 0.05,
        'drop_threshold': 0.03,
        'account1_target': 0.10
    }

    strategy = SevenSplitStrategy(params)

    # Account 1 buys at $100
    strategy.on_data(datetime(2020, 1, 1), {
        'AAPL': Bar(
            timestamp=datetime(2020, 1, 1),
            open=100.0, high=102.0, low=99.0, close=100.0, volume=1000000
        )
    })
    assert strategy.accounts[0]['shares'] > 0

    # Account 2 buys at $96 (4% drop from Account 1)
    strategy.on_data(datetime(2020, 1, 2), {
        'AAPL': Bar(
            timestamp=datetime(2020, 1, 2),
            open=97.0, high=98.0, low=95.0, close=96.0, volume=1000000
        )
    })
    assert strategy.accounts[1]['shares'] > 0

    # Account 3 buys at $93 (3.1% drop from Account 2)
    strategy.on_data(datetime(2020, 1, 3), {
        'AAPL': Bar(
            timestamp=datetime(2020, 1, 3),
            open=94.0, high=95.0, low=92.0, close=93.0, volume=1000000
        )
    })
    assert strategy.accounts[2]['shares'] > 0

    # Account 4 buys at $90 (3.2% drop from Account 3)
    strategy.on_data(datetime(2020, 1, 4), {
        'AAPL': Bar(
            timestamp=datetime(2020, 1, 4),
            open=91.0, high=92.0, low=89.0, close=90.0, volume=1000000
        )
    })
    assert strategy.accounts[3]['shares'] > 0

    # Verify all 4 accounts have positions
    active_accounts = sum(1 for acc in strategy.accounts if acc['shares'] > 0)
    assert active_accounts == 4
