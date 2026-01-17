"""
Script to download sample stock data from Yahoo Finance
Downloads AAPL, MSFT, and SPY data from 2020-01-01 to 2023-12-31
"""
import yfinance as yf
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from app.config import DATA_DIR


def download_stock_data(symbol: str, start_date: str, end_date: str, output_dir: Path):
    """Download stock data and save as CSV"""
    print(f"Downloading {symbol}...")

    try:
        # Download data
        stock = yf.Ticker(symbol)
        df = stock.history(start=start_date, end=end_date)

        if df.empty:
            print(f"Error: No data found for {symbol}")
            return False

        # Reset index to make Date a column
        df.reset_index(inplace=True)

        # Select and rename columns
        df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]

        # Save to CSV
        output_file = output_dir / f"{symbol}.csv"
        df.to_csv(output_file, index=False)

        print(f"✓ Saved {len(df)} rows to {output_file}")
        return True

    except Exception as e:
        print(f"✗ Error downloading {symbol}: {e}")
        return False


def main():
    # Ensure data directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Symbols to download
    symbols = ["AAPL", "MSFT", "SPY"]
    start_date = "2020-01-01"
    end_date = "2023-12-31"

    print(f"Downloading stock data from {start_date} to {end_date}")
    print(f"Output directory: {DATA_DIR}\n")

    # Download each symbol
    success_count = 0
    for symbol in symbols:
        if download_stock_data(symbol, start_date, end_date, DATA_DIR):
            success_count += 1

    print(f"\n{success_count}/{len(symbols)} downloads completed successfully")


if __name__ == "__main__":
    main()
