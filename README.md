# US Stock Backtesting System

A comprehensive backtesting system for testing US stock trading strategies with historical data. Features a Python + FastAPI backend and a clean web interface for running and visualizing backtests.

## Features

- **DCA Strategy**: Dollar-cost averaging with configurable intervals (daily, weekly, monthly)
- **Performance Metrics**: Total return, annualized return, max drawdown, Sharpe ratio, and more
- **Visual Analytics**: Interactive equity curve charts and detailed trade history
- **Extensible Architecture**: Easy to add new trading strategies
- **Sample Data**: Pre-loaded with AAPL, MSFT, and SPY historical data (2020-2023)

## Technology Stack

- **Backend**: Python 3.12, FastAPI, Pandas, NumPy
- **Frontend**: Vanilla JavaScript, Chart.js
- **Data**: CSV files with Yahoo Finance data

## Project Structure

```
us-stock-simulation/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuration
│   │   ├── models/              # Data models
│   │   ├── core/                # Core logic (portfolio, data loader, metrics)
│   │   ├── strategies/          # Trading strategies
│   │   ├── engine/              # Backtest engine
│   │   └── api/                 # API routes
│   ├── tests/                   # Tests
│   └── requirements.txt         # Python dependencies
├── data/
│   └── sample/                  # Sample CSV data
├── frontend/
│   ├── index.html               # Main page
│   └── static/                  # CSS and JavaScript
└── scripts/
    └── download_sample_data.py  # Data download script
```

## Installation

### Prerequisites

- Python 3.12 or higher
- pip

### Setup

1. **Clone or navigate to the project directory**

```bash
cd us-stock-simulation
```

2. **Install Python dependencies**

```bash
cd backend
pip install -r requirements.txt
```

3. **Download sample data (if not already present)**

```bash
cd ..
python3 scripts/download_sample_data.py
```

## Usage

### Start the Server

```bash
cd backend
uvicorn app.main:app --reload
```

The server will start at `http://localhost:8000`

### Use the Web Interface

1. Open your browser and navigate to `http://localhost:8000`
2. Configure your backtest:
   - Select a strategy (DCA)
   - Choose a stock symbol (AAPL, MSFT, or SPY)
   - Set investment amount and interval
   - Choose date range
   - Set initial capital
3. Click "Run Backtest"
4. View results including:
   - Performance metrics
   - Equity curve chart
   - Trade history

### API Endpoints

#### Run Backtest

```bash
POST /api/v1/backtest/run
```

**Request Body:**
```json
{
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
```

**Response:**
```json
{
  "success": true,
  "metrics": {
    "total_return": 0.45,
    "annualized_return": 0.12,
    "max_drawdown": -0.18,
    "sharpe_ratio": 1.35,
    "total_trades": 48,
    "final_value": 14500
  },
  "equity_curve": [...],
  "trades": [...]
}
```

#### Get Available Symbols

```bash
GET /api/v1/data/symbols
```

Returns list of available stock symbols.

#### Get Available Strategies

```bash
GET /api/v1/strategies
```

Returns list of implemented strategies.

## Running Tests

```bash
cd backend
pytest tests/ -v
```

With coverage:

```bash
pytest tests/ -v --cov=app
```

## Example: DCA Strategy Backtest

Test a monthly $1000 DCA strategy on AAPL from 2020-2023:

```bash
curl -X POST http://localhost:8000/api/v1/backtest/run \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

## Performance Metrics

The system calculates the following metrics:

- **Total Return**: Overall percentage gain/loss
- **Annualized Return**: CAGR (Compound Annual Growth Rate)
- **Max Drawdown**: Largest peak-to-trough decline
- **Sharpe Ratio**: Risk-adjusted return (assumes 2% risk-free rate)
- **Volatility**: Annualized standard deviation of returns
- **Win Rate**: Percentage of profitable trades
- **Total Trades**: Number of executed trades

## Adding New Strategies

To add a new trading strategy:

1. Create a new file in `backend/app/strategies/`
2. Extend the `BaseStrategy` class
3. Implement the `on_data()` method
4. Register the strategy in `registry.py`

Example:

```python
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order

class MyStrategy(BaseStrategy):
    def on_data(self, timestamp, bars):
        # Your strategy logic here
        orders = []
        # Generate orders based on your logic
        return orders

# Register in registry.py
StrategyRegistry.register('my_strategy', MyStrategy)
```

## Data Format

CSV files should have the following format:

```csv
Date,Open,High,Low,Close,Volume
2023-01-03,130.28,130.90,124.17,125.07,112117500
2023-01-04,126.89,128.66,125.08,126.36,89113600
```

## Configuration

Edit `backend/app/config.py` to modify:

- Data directory path
- API settings
- CORS allowed origins
- Logging level

## Important Notes

- **Look-ahead Bias Prevention**: The engine processes data in chronological order
- **Fractional Shares**: DCA strategy supports fractional share purchases
- **Order Execution**: Uses closing prices for order execution
- **Trading Days**: Automatically skips weekends and holidays
- **Transaction Costs**: Not included in initial version

## API Documentation

FastAPI provides automatic interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, start the server on a different port:

```bash
uvicorn app.main:app --reload --port 8080
```

### Data Files Not Found

Ensure sample data is downloaded:

```bash
python3 scripts/download_sample_data.py
```

### Module Import Errors

Make sure you're in the backend directory when running the server:

```bash
cd backend
uvicorn app.main:app --reload
```

## License

This project is for educational purposes.

## Version

1.0.0
