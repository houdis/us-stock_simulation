"""
Data loader module for loading stock data from CSV files
"""
from datetime import datetime
from pathlib import Path
from typing import Optional
import pandas as pd
from ..config import DATA_DIR
from ..models.market_data import Bar, StockData


class DataLoader:
    """Loads and caches stock data from CSV files"""

    def __init__(self, data_dir: Path = DATA_DIR):
        self.data_dir = data_dir
        self._cache = {}

    def load_stock_data(
        self,
        symbol: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> StockData:
        """
        Load stock data from CSV file

        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            start_date: Optional start date filter
            end_date: Optional end date filter

        Returns:
            StockData object containing bars

        Raises:
            FileNotFoundError: If CSV file doesn't exist
            ValueError: If data is invalid or empty
        """
        # Check cache
        cache_key = f"{symbol}_{start_date}_{end_date}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Load CSV file
        csv_path = self.data_dir / f"{symbol}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"Data file not found: {csv_path}")

        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            raise ValueError(f"Error reading CSV file: {e}")

        # Validate required columns
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        # Convert Date column to datetime (timezone-naive)
        df['Date'] = pd.to_datetime(df['Date'], utc=True).dt.tz_localize(None)

        # Filter by date range if provided
        if start_date:
            df = df[df['Date'] >= start_date]
        if end_date:
            df = df[df['Date'] <= end_date]

        # Validate data
        if df.empty:
            raise ValueError(f"No data found for {symbol} in specified date range")

        # Check for missing values
        if df[required_cols].isnull().any().any():
            raise ValueError(f"Data contains missing values")

        # Sort by date
        df = df.sort_values('Date')

        # Convert to Bar objects
        bars = []
        for _, row in df.iterrows():
            try:
                bar = Bar(
                    timestamp=row['Date'].to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=int(row['Volume'])
                )
                bars.append(bar)
            except Exception as e:
                raise ValueError(f"Error converting row to Bar: {e}")

        stock_data = StockData(symbol=symbol, bars=bars)

        # Cache the result
        self._cache[cache_key] = stock_data

        return stock_data

    def get_available_symbols(self) -> list[str]:
        """Get list of available symbols from data directory"""
        csv_files = list(self.data_dir.glob("*.csv"))
        return [f.stem for f in csv_files]

    def clear_cache(self):
        """Clear the data cache"""
        self._cache.clear()
