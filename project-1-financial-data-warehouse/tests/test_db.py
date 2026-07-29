import os
import pytest
from src.db_connector import DBConnector

@pytest.fixture(scope="module")
def db():
    """Fixture that initializes the DBConnector and closes it after all tests finish."""
    connector = DBConnector()
    yield connector
    connector.close()

def test_db_connection(db):
    """Verifies that we can successfully connect to the PostgreSQL instance."""
    conn = db.get_connection()
    assert conn is not None
    assert conn.closed == 0

def test_dimension_tables_seeded(db):
    """Verifies that dim_assets and dim_macro_indicators were seeded correctly."""
    assets = db.execute_query("SELECT * FROM dim_assets;")
    assert len(assets) >= 4
    tickers = {asset["ticker"] for asset in assets}
    assert "AAPL" in tickers
    assert "MSFT" in tickers

    indicators = db.execute_query("SELECT * FROM dim_macro_indicators;")
    assert len(indicators) >= 4
    indicator_codes = {ind["indicator_code"] for ind in indicators}
    assert "DGS10" in indicator_codes
    assert "VIXCLS" in indicator_codes

def test_fact_tables_populated(db):
    """Verifies that the fact tables have received historical data from ETL."""
    price_count = db.execute_query("SELECT COUNT(*) AS cnt FROM fact_asset_prices;")[0]["cnt"]
    assert price_count > 0

    macro_count = db.execute_query("SELECT COUNT(*) AS cnt FROM fact_macro_data;")[0]["cnt"]
    assert macro_count > 0

def test_daily_returns_view(db):
    """Verifies that the daily return calculation view works and generates returns."""
    sample_returns = db.execute_query("""
        SELECT * FROM v_asset_daily_returns 
        WHERE ticker = 'AAPL' 
        ORDER BY timestamp ASC 
        LIMIT 10;
    """)
    # First row return will be null or 0 since it has no LAG row, subsequent rows should have values
    assert len(sample_returns) > 0
    # Check that columns exist in result
    assert "daily_return" in sample_returns[0]
    assert "adj_close" in sample_returns[0]

def test_rolling_metrics_function(db):
    """Verifies that the PL/pgSQL function calculates rolling indicators."""
    metrics = db.execute_query("SELECT * FROM get_rolling_asset_metrics('AAPL', 30) LIMIT 100;")
    assert len(metrics) > 0
    # Volatility should be calculated (not null) after the window size (30 days) is satisfied
    volatilities = [row["rolling_volatility"] for row in metrics if row["rolling_volatility"] is not None]
    assert len(volatilities) > 0

def test_correlation_function(db):
    """Verifies that the correlation calculation PL/pgSQL function runs and returns a coefficient."""
    # Run over a 1 year period (2024-01-01 to 2024-12-31)
    corr = db.execute_query("""
        SELECT calculate_asset_macro_correlation('AAPL', 'VIXCLS', '2024-01-01', '2024-12-31') AS correlation;
    """)[0]["correlation"]
    assert corr is not None
    # Correlation coefficient must be between -1.0 and 1.0
    assert -1.0 <= float(corr) <= 1.0
