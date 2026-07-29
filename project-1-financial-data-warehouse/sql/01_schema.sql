-- 01_schema.sql: Database structures, tables, and hypertable conversions.

-- [NOTE] TimescaleDB extension is disabled because we are running on standard local PostgreSQL.
-- If you run this on a server with TimescaleDB, you can uncomment these lines.
-- CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

---------------------------------------------------------
-- DIMENSION TABLES (Relational - slow changing)
---------------------------------------------------------

-- 1. dim_assets: Stocks, ETFs, Indexes, Commodities, etc.
CREATE TABLE IF NOT EXISTS dim_assets (
    asset_id SERIAL PRIMARY KEY,
    ticker VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    asset_class VARCHAR(30) NOT NULL, -- e.g., 'Equity', 'Commodity', 'Fixed Income', 'Index'
    sector VARCHAR(50),               -- e.g., 'Technology', 'Financials'
    country VARCHAR(50) DEFAULT 'US',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. dim_macro_indicators: Economic data tracking definitions
CREATE TABLE IF NOT EXISTS dim_macro_indicators (
    indicator_id SERIAL PRIMARY KEY,
    indicator_code VARCHAR(30) UNIQUE NOT NULL, -- e.g., 'DGS10', 'CPIAUCSL', 'VIXCLS'
    name VARCHAR(100) NOT NULL,
    description TEXT,
    source VARCHAR(50) DEFAULT 'FRED',          -- e.g., 'FRED', 'ECB'
    frequency VARCHAR(20),                      -- e.g., 'Daily', 'Monthly', 'Quarterly'
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

---------------------------------------------------------
-- FACT TABLES (Time-Series / Hypertables)
---------------------------------------------------------

-- 3. fact_asset_prices: Daily market data
CREATE TABLE IF NOT EXISTS fact_asset_prices (
    timestamp TIMESTAMPTZ NOT NULL,
    asset_id INT NOT NULL,
    open NUMERIC(15, 6),
    high NUMERIC(15, 6),
    low NUMERIC(15, 6),
    close NUMERIC(15, 6) NOT NULL,
    adj_close NUMERIC(15, 6),
    volume BIGINT,
    FOREIGN KEY (asset_id) REFERENCES dim_assets(asset_id) ON DELETE CASCADE,
    PRIMARY KEY (asset_id, timestamp)
);

-- 4. fact_macro_data: Daily or monthly macroeconomic data points
CREATE TABLE IF NOT EXISTS fact_macro_data (
    timestamp TIMESTAMPTZ NOT NULL,
    indicator_id INT NOT NULL,
    value NUMERIC(12, 6) NOT NULL,
    FOREIGN KEY (indicator_id) REFERENCES dim_macro_indicators(indicator_id) ON DELETE CASCADE,
    PRIMARY KEY (indicator_id, timestamp)
);

---------------------------------------------------------
-- HYPERTABLE CONVERSION (Disabled for Standard PostgreSQL)
---------------------------------------------------------
-- SELECT create_hypertable('fact_asset_prices', 'timestamp', if_not_exists => TRUE);
-- SELECT create_hypertable('fact_macro_data', 'timestamp', if_not_exists => TRUE);
