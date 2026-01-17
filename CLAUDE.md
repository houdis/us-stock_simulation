# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

US Stock Backtesting System - A Python/FastAPI-based backtesting framework for testing US stock trading strategies with historical data. The system includes a web interface for running backtests and visualizing results.

## Development Commands

### Running the Server

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server runs at http://localhost:8000 with automatic reload on code changes.

### Running Tests

```bash
cd backend
pytest tests/ -v
```

With coverage:

```bash
pytest tests/ -v --cov=app
```

Run specific test file:

```bash
pytest tests/test_dca_strategy.py -v
```

### Installing Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Downloading Sample Data

```bash
python3 scripts/download_sample_data.py
```

## Architecture Overview

### Core Components

**BacktestEngine** (backend/app/engine/backtest_engine.py)
- Orchestrates the entire backtest process
- Loads historical data for specified symbols and date ranges
- Iterates chronologically through timestamps (prevents look-ahead bias)
- Calls strategy.on_data() at each timestamp to get orders
- Executes orders through Portfolio
- Tracks equity curve over time
- Calculates final performance metrics
- Special handling: quantity=1 for buy orders means "buy with 95% of cash", quantity>=999999 for sell orders means "sell all shares"

**Portfolio** (backend/app/core/portfolio.py)
- Manages cash and positions (holdings)
- Executes buy/sell orders
- Tracks all trades and order history
- Calculates portfolio value with current market prices
- Handles fractional shares
- Rejects orders with insufficient cash/shares

**DataLoader** (backend/app/core/data_loader.py)
- Loads CSV data from data/sample/ directory
- Returns StockData objects with chronological bars
- Each bar has: timestamp, open, high, low, close, volume

**BaseStrategy** (backend/app/strategies/base.py)
- Abstract base class for all trading strategies
- Key method: on_data(timestamp, bars) -> List[Order]
- Subclasses implement specific trading logic
- State is maintained across calls (instance variables)

**StrategyRegistry** (backend/app/strategies/registry.py)
- Central registry mapping strategy names to classes
- Use StrategyRegistry.register('name', StrategyClass) to register
- Use StrategyRegistry.get_strategy('name', params) to instantiate
- Provides Korean names and descriptions for frontend

### Strategy Flow

1. User submits backtest request via API
2. BacktestEngine loads data for symbols/date range
3. Engine creates Portfolio with initial capital
4. For each timestamp in chronological order:
   - Engine gets current bars for all symbols
   - Calls strategy.on_data(timestamp, bars)
   - Strategy returns list of Order objects
   - Engine executes orders through Portfolio
   - Engine records equity curve point
5. Engine calculates metrics from equity curve and trades
6. Returns BacktestResult with metrics, equity curve, trades

### Data Models

**Order** (models/trade.py)
- Represents intent to trade: symbol, side (BUY/SELL), quantity, price
- Status: PENDING, FILLED, REJECTED

**Trade** (models/trade.py)
- Represents executed trade: symbol, side, quantity, price, timestamp, value

**Position** (models/trade.py)
- Current holding: symbol, quantity, average price, total cost

**Bar** (models/market_data.py)
- Single price data point: timestamp, open, high, low, close, volume

**StockData** (models/market_data.py)
- Collection of bars for one symbol with helper method get_bar_at(timestamp)

## Implemented Strategies

### DCA (Dollar Cost Averaging)
- File: backend/app/strategies/dca.py
- Invests fixed amount at regular intervals (daily/weekly/monthly)
- Parameters: symbol, investment_amount, interval

### SMA Crossover
- File: backend/app/strategies/sma_crossover.py
- Buys on golden cross (short MA > long MA), sells on death cross
- Parameters: symbol, short_window, long_window

### RSI
- File: backend/app/strategies/rsi.py
- Buys when RSI < oversold threshold, sells when RSI > overbought threshold
- Parameters: symbol, period, oversold, overbought

### Buy & Hold
- File: backend/app/strategies/buy_hold.py
- Buys on first day with all capital, holds until end
- Parameters: symbol

### Infinite Buy (무한매수법 v2.1)
- File: backend/app/strategies/infinite_buy.py
- Korean quantitative strategy for 3x leveraged ETFs
- Splits capital into 40 daily buys, sells at 10% profit
- "Soul mode" activates after 40 rounds if still holding
- Parameters: symbol, n_splits (40), target_profit (0.10)

### Seven Split (세븐스플릿)
- File: backend/app/strategies/seven_split.py
- Korean account splitting strategy (박성현 author)
- Splits portfolio into N accounts (default 7)
- Account #1: Long-term, sells at 10%+ profit
- Accounts #2-N: Short-term, sells on any profit
- Buys next account when previous drops 3%
- Parameters: symbol, n_accounts (7), drop_threshold (0.03), account1_target (0.10)

## Adding New Strategies

1. Create file in backend/app/strategies/
2. Extend BaseStrategy
3. Implement on_data(timestamp, bars) -> List[Order]
4. Register in backend/app/strategies/registry.py:
   ```python
   from .my_strategy import MyStrategy
   StrategyRegistry.register('my_strategy', MyStrategy)
   ```
5. Add Korean description in StrategyRegistry.list_strategies()
6. Strategy state persists across on_data() calls via instance variables

Example:
```python
class MyStrategy(BaseStrategy):
    def __init__(self, parameters):
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.state = 0  # Persists across calls

    def on_data(self, timestamp, bars):
        orders = []
        if self.symbol not in bars:
            return orders

        bar = bars[self.symbol]
        # Your logic here
        if should_buy:
            orders.append(Order(
                symbol=self.symbol,
                side=OrderSide.BUY,
                quantity=shares,
                timestamp=timestamp,
                price=bar.close
            ))

        return orders
```

## Important Implementation Details

### Look-ahead Bias Prevention
- BacktestEngine processes data chronologically
- Strategy receives only past data at each timestamp
- No future data is accessible

### Order Execution
- All orders execute at closing price
- Buy orders check cash availability
- Sell orders check share availability
- Failed orders are rejected and logged

### Special Order Quantities
In BacktestEngine (line 87-117):
- Buy with quantity=1: "Buy with 95% of available cash"
- Sell with quantity>=999999: "Sell all shares of symbol"
These are signals from strategies for full position sizing.

### Fractional Shares
- System supports fractional share quantities (float)
- Useful for DCA strategies with fixed dollar amounts

### Korean Strategy Notes
- 무한매수법 (Infinite Buy): Designed for volatile 3x ETFs like TQQQ, SOXL
- 세븐스플릿 (Seven Split): Designed for stable assets like SPY, QQQ
- Korean descriptions in StrategyRegistry help users understand strategies

## API Structure

Routes in backend/app/api/routes/:
- backtest.py: POST /api/v1/backtest/run
- data.py: GET /api/v1/data/symbols
- strategies.py: GET /api/v1/strategies

Request format:
```json
{
  "strategy": {
    "strategy_type": "dca",
    "parameters": {"symbol": "AAPL", "investment_amount": 1000, "interval": "monthly"}
  },
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "initial_capital": 10000
}
```

## Configuration

backend/app/config.py:
- DATA_DIR: Path to CSV data files (data/sample/)
- ALLOWED_ORIGINS: CORS settings
- API_V1_PREFIX: "/api/v1"

## Testing Conventions

- Test files in backend/tests/ follow pattern test_*.py
- Use pytest fixtures for common setup
- Test both success and error cases
- Mock external dependencies if needed

## Common Pitfalls

1. **Forgetting to register strategies**: Must add to StrategyRegistry in registry.py
2. **Look-ahead bias**: Never access data beyond current timestamp in on_data()
3. **State management**: Strategy state must be in instance variables, not globals
4. **Order execution timing**: Orders execute at current bar's close price
5. **Module imports**: Always run from backend/ directory to maintain proper Python path
