# Quick Start Guide

## Installation

1. **Install dependencies**

```bash
cd backend
pip install -r requirements.txt
```

2. **Verify sample data exists**

```bash
ls -la ../data/sample/
# Should see AAPL.csv, MSFT.csv, SPY.csv
```

If data is missing, download it:

```bash
python3 ../scripts/download_sample_data.py
```

## Running the Server

Start the FastAPI server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Testing the System

### 1. Open Web Interface

Open your browser and navigate to: `http://localhost:8000`

### 2. Configure Backtest

- **Strategy Type**: DCA
- **Stock Symbol**: AAPL
- **Investment Amount**: 1000
- **Interval**: monthly
- **Start Date**: 2020-01-01
- **End Date**: 2023-12-31
- **Initial Capital**: 10000

### 3. Click "Run Backtest"

You should see results including:
- Performance metrics (total return, Sharpe ratio, max drawdown, etc.)
- Equity curve chart
- Trade history table

### 4. Test API Directly (Optional)

Using curl:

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

Get available symbols:

```bash
curl http://localhost:8000/api/v1/data/symbols
```

Get available strategies:

```bash
curl http://localhost:8000/api/v1/strategies
```

## Running Tests

```bash
cd backend
pytest tests/ -v
```

Expected output:
```
10 passed
```

## Expected Results (Example)

For a DCA backtest of AAPL from 2020-2023 with $1000 monthly investments:

- **Total Return**: ~50-60%
- **Annualized Return**: ~12-15%
- **Max Drawdown**: ~15-25%
- **Sharpe Ratio**: 1.0-1.5
- **Total Trades**: 48 (one per month)

Results will vary based on the exact date range and market conditions.

## Troubleshooting

### Port already in use

Change the port:

```bash
uvicorn app.main:app --reload --port 8080
```

### Module not found errors

Make sure you're in the backend directory:

```bash
cd backend
```

### Data file not found

Download sample data:

```bash
python3 ../scripts/download_sample_data.py
```

## Next Steps

- Try different symbols (MSFT, SPY)
- Adjust investment amounts and intervals
- Experiment with different date ranges
- Review the code to understand the implementation
- Add your own trading strategies (see README.md)

## API Documentation

Interactive API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
