import yfinance as yf
import pandas as pd
from typing import Optional

def fetch_historical_data(ticker: str, start_date: str, end_date: Optional[str] = None, interval: str = "1d") -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a given ticker from Yahoo Finance.
    
    Args:
        ticker: The stock ticker (e.g., 'AAPL').
        start_date: Start date string in 'YYYY-MM-DD' format.
        end_date: End date string in 'YYYY-MM-DD' format. If None, fetches up to today.
        interval: Data interval. Default is '1d'. Valid intervals: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo.
        
    Returns:
        A pandas DataFrame with OHLCV data.
    """
    print(f"Fetching {ticker} data from {start_date} to {end_date or 'latest'} with interval {interval}...")
    try:
        data = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False)
        if data.empty:
            print(f"Warning: No data found for {ticker} in the given date range.")
            return pd.DataFrame()
        
        # Flatten MultiIndex columns if returning multiple tickers or weird formatting from newest yfinance
        if isinstance(data.columns, pd.MultiIndex):
             # For a single ticker, yfinance sometimes has Price as level 0 and Ticker as level 1
             data.columns = [col[0] for col in data.columns]
             
        # Clean column names
        data.columns = [col.lower() for col in data.columns]
        data.index.name = 'date'
        
        return data
        
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Test
    df = fetch_historical_data("AAPL", start_date="2023-01-01", end_date="2023-12-31")
    print(df.head())
