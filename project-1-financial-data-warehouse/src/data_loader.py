import sys
import logging
from datetime import datetime
import pandas as pd
import numpy as np
import yfinance as yf
from db_connector import DBConnector

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("DataLoader")

class DataLoader:
    """
    ETL Pipeline class for loading asset prices and macroeconomic indicators
    into the TimescaleDB Financial Data Warehouse.
    """

    def __init__(self, db_connector: DBConnector):
        self.db = db_connector

    def seed_dimensions(self) -> None:
        """
        Seeds dim_assets and dim_macro_indicators with initial asset/macro definitions.
        Uses INSERT ON CONFLICT DO NOTHING to ensure idempotency.
        """
        logger.info("Seeding Dimension Tables...")

        # 1. Assets to track
        assets = [
            ("AAPL", "Apple Inc.", "Equity", "Technology", "US"),
            ("MSFT", "Microsoft Corporation", "Equity", "Technology", "US"),
            ("SPY", "S&P 500 ETF", "Index", "Market Index", "US"),
            ("GLD", "SPDR Gold Shares", "Commodity", "Precious Metals", "US")
        ]
        
        insert_asset_query = """
            INSERT INTO dim_assets (ticker, name, asset_class, sector, country)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (ticker) DO NOTHING;
        """
        for asset in assets:
            self.db.execute_non_query(insert_asset_query, asset)

        # 2. Macroeconomic indicators to track
        macro_indicators = [
            ("DGS10", "10-Year Treasury Yield", "10-Year US Treasury yield representing benchmark interest rate.", "FRED", "Daily"),
            ("VIXCLS", "CBOE Volatility Index (VIX)", "Fear index tracking S&P 500 options implied volatility.", "FRED", "Daily"),
            ("FEDFUNDS", "Effective Federal Funds Rate", "US benchmark interest rate set by the Federal Reserve.", "FRED", "Monthly"),
            ("CPIAUCSL", "Consumer Price Index (CPI)", "Consumer Price Index representing US inflation indicators.", "FRED", "Monthly")
        ]

        insert_macro_query = """
            INSERT INTO dim_macro_indicators (indicator_code, name, description, source, frequency)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (indicator_code) DO NOTHING;
        """
        for indicator in macro_indicators:
            self.db.execute_non_query(insert_macro_query, indicator)
            
        logger.info("Dimension seeding completed successfully.")

    def get_asset_mappings(self) -> dict:
        """Queries dim_assets and returns a mapping dictionary of {ticker: asset_id}."""
        results = self.db.execute_query("SELECT ticker, asset_id FROM dim_assets;")
        return {row["ticker"]: row["asset_id"] for row in results}

    def get_macro_mappings(self) -> dict:
        """Queries dim_macro_indicators and returns a mapping dictionary of {code: indicator_id}."""
        results = self.db.execute_query("SELECT indicator_code, indicator_id FROM dim_macro_indicators;")
        return {row["indicator_code"]: row["indicator_id"] for row in results}

    def fetch_and_load_asset_prices(self, tickers: list, start_date: str, end_date: str) -> None:
        """
        Downloads historical price data from Yahoo Finance, cleans it,
        and performs bulk upserts into fact_asset_prices.
        """
        logger.info(f"Fetching market data from Yahoo Finance for tickers: {tickers} from {start_date} to {end_date}...")
        mappings = self.get_asset_mappings()
        
        # Download multiple tickers as single DataFrame
        df = yf.download(tickers, start=start_date, end=end_date, group_by='ticker')

        if df.empty:
            logger.warning("No data downloaded from Yahoo Finance.")
            return

        records_to_insert = []

        # Iterate over tickers and construct standard record formats
        for ticker in tickers:
            if ticker not in mappings:
                logger.error(f"Ticker {ticker} not found in dim_assets! Seed first.")
                continue

            asset_id = mappings[ticker]
            
            # Extract asset specific slice from yfinance multi-index DataFrame
            if len(tickers) == 1:
                ticker_df = df.copy()
            else:
                ticker_df = df[ticker].copy()
                
            ticker_df = ticker_df.dropna(subset=['Close'])
            ticker_df = ticker_df.reset_index()

            for _, row in ticker_df.iterrows():
                # Format timestamp to UTC ISO format for compatibility with Timestamptz
                dt = row['Date']
                if not isinstance(dt, datetime):
                    dt = pd.to_datetime(dt)
                
                # Make datetime timezone-aware (UTC)
                timestamp_utc = dt.tz_localize('UTC') if dt.tzinfo is None else dt.tz_convert('UTC')

                # Cast numeric values, replacing missing values with None
                open_val = float(row['Open']) if not pd.isna(row['Open']) else None
                high_val = float(row['High']) if not pd.isna(row['High']) else None
                low_val = float(row['Low']) if not pd.isna(row['Low']) else None
                close_val = float(row['Close'])
                adj_close_val = float(row['Adj Close']) if 'Adj Close' in row and not pd.isna(row['Adj Close']) else close_val
                volume_val = int(row['Volume']) if not pd.isna(row['Volume']) else None

                records_to_insert.append((
                    timestamp_utc,
                    asset_id,
                    open_val,
                    high_val,
                    low_val,
                    close_val,
                    adj_close_val,
                    volume_val
                ))

        if not records_to_insert:
            logger.warning("No records prepared for insertion.")
            return

        # Execute bulk upsert (INSERT ON CONFLICT DO UPDATE)
        upsert_query = """
            INSERT INTO fact_asset_prices (timestamp, asset_id, open, high, low, close, adj_close, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (asset_id, timestamp) DO UPDATE SET
                open = EXCLUDED.open,
                high = EXCLUDED.high,
                low = EXCLUDED.low,
                close = EXCLUDED.close,
                adj_close = EXCLUDED.adj_close,
                volume = EXCLUDED.volume;
        """
        self.db.execute_batch(upsert_query, records_to_insert)
        logger.info(f"Loaded {len(records_to_insert)} records into fact_asset_prices.")

    def fetch_and_load_macro_data(self, indicator_codes: list, start_date: str, end_date: str) -> None:
        """
        Downloads economic data from FRED public CSV endpoint, handles cleaning,
        and bulk upserts into fact_macro_data.
        """
        mappings = self.get_macro_mappings()
        
        for code in indicator_codes:
            if code not in mappings:
                logger.error(f"Macro indicator {code} not found in database. Seed first.")
                continue
                
            indicator_id = mappings[code]
            logger.info(f"Fetching macro indicator {code} from FRED...")
            
            # Download directly from FRED's public CSV API
            url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}"
            try:
                df = pd.read_csv(url)
            except Exception as e:
                logger.error(f"Failed to fetch {code} from FRED: {e}")
                continue

            # Data cleaning
            # FRED CSV columns: 'DATE', '<INDICATOR_ID>'
            df.columns = ['date', 'value']
            df['date'] = pd.to_datetime(df['date'])
            
            # FRED represents holidays/missing data with a period '.'
            df['value'] = df['value'].replace('.', np.nan)
            df = df.dropna(subset=['value'])
            
            # Filter by date range
            df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
            df['value'] = df['value'].astype(float)

            records_to_insert = []
            for _, row in df.iterrows():
                dt = row['date']
                timestamp_utc = dt.tz_localize('UTC') if dt.tzinfo is None else dt.tz_convert('UTC')
                records_to_insert.append((
                    timestamp_utc,
                    indicator_id,
                    float(row['value'])
                ))

            if not records_to_insert:
                logger.warning(f"No records prepared for indicator {code}.")
                continue

            upsert_query = """
                INSERT INTO fact_macro_data (timestamp, indicator_id, value)
                VALUES (%s, %s, %s)
                ON CONFLICT (indicator_id, timestamp) DO UPDATE SET
                    value = EXCLUDED.value;
            """
            self.db.execute_batch(upsert_query, records_to_insert)
            logger.info(f"Loaded {len(records_to_insert)} records for indicator {code}.")

    def run_etl(self, start_date: str = "2023-01-01", end_date: str = None) -> None:
        """Runs the entire database initialization and load processes."""
        if end_date is None:
            end_date = datetime.today().strftime('%Y-%m-%d')

        logger.info("Starting Financial Data Warehouse ETL Process...")
        self.seed_dimensions()
        
        # Ingest asset market prices
        tickers = ["AAPL", "MSFT", "SPY", "GLD"]
        self.fetch_and_load_asset_prices(tickers, start_date, end_date)
        
        # Ingest macroeconomic indicators
        indicators = ["DGS10", "VIXCLS", "FEDFUNDS", "CPIAUCSL"]
        self.fetch_and_load_macro_data(indicators, start_date, end_date)
        
        logger.info("ETL process completed successfully.")

if __name__ == "__main__":
    connector = DBConnector()
    loader = DataLoader(connector)
    # Default execution fills data from 2024 to present
    loader.run_etl(start_date="2024-01-01")
    connector.close()
