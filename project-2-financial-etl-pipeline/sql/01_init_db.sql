-- 1. TimescaleDB eklentisini aktif et (Artık Docker'da olduğumuz için hata vermez!)
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

---------------------------------------------------------
-- BOYUT TABLOLARI (Dimensions)
---------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_assets (
    asset_id SERIAL PRIMARY KEY,
    ticker VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    asset_class VARCHAR(30) NOT NULL,
    sector VARCHAR(50),
    country VARCHAR(50) DEFAULT 'US',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_macro_indicators (
    indicator_id SERIAL PRIMARY KEY,
    indicator_code VARCHAR(30) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    source VARCHAR(50) DEFAULT 'FRED',
    frequency VARCHAR(20),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

---------------------------------------------------------
-- OLGU TABLOLARI (Facts - Zaman Serileri)
---------------------------------------------------------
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

CREATE TABLE IF NOT EXISTS fact_macro_data (
    timestamp TIMESTAMPTZ NOT NULL,
    indicator_id INT NOT NULL,
    value NUMERIC(12, 6) NOT NULL,
    FOREIGN KEY (indicator_id) REFERENCES dim_macro_indicators(indicator_id) ON DELETE CASCADE,
    PRIMARY KEY (indicator_id, timestamp)
);

CREATE TABLE IF NOT EXISTS fact_forex_rates (
    timestamp TIMESTAMPTZ NOT NULL,
    base_currency VARCHAR(3) NOT NULL,
    quote_currency VARCHAR(3) NOT NULL,
    rate NUMERIC(15, 6) NOT NULL,
    PRIMARY KEY (base_currency, quote_currency, timestamp)
);

CREATE TABLE IF NOT EXISTS fact_sec_filings (
    accession_number VARCHAR(30) PRIMARY KEY,
    ticker VARCHAR(15) NOT NULL,
    cik VARCHAR(15) NOT NULL,
    form VARCHAR(10) NOT NULL,
    filing_date DATE NOT NULL,
    report_date DATE NOT NULL,
    primary_document VARCHAR(100) NOT NULL
);

---------------------------------------------------------
-- TIMESCALEDB HYPERTABLE DÖNÜŞÜMLERİ
---------------------------------------------------------
-- Bu komutlar tabloları zaman bazlı otomatik bölümlere ayırır
SELECT create_hypertable('fact_asset_prices', 'timestamp', if_not_exists => TRUE);
SELECT create_hypertable('fact_macro_data', 'timestamp', if_not_exists => TRUE);
SELECT create_hypertable('fact_forex_rates', 'timestamp', if_not_exists => TRUE);

---------------------------------------------------------
-- İNDEKSLEME
---------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_asset_prices_time ON fact_asset_prices (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_dim_assets_class ON dim_assets (asset_class);
CREATE INDEX IF NOT EXISTS idx_dim_assets_sector ON dim_assets (sector);
CREATE INDEX IF NOT EXISTS idx_macro_data_time ON fact_macro_data (timestamp DESC);

---------------------------------------------------------
-- TIMESCALEDB DATA COMPRESSION (Sıkıştırma Politikaları)
---------------------------------------------------------
-- 30 günden eski verileri sıkıştırarak disk alanından %90 tasarruf sağlıyoruz
ALTER TABLE fact_asset_prices SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'asset_id',
    timescaledb.compress_orderby = 'timestamp DESC'
);
ALTER TABLE fact_macro_data SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'indicator_id',
    timescaledb.compress_orderby = 'timestamp DESC'
);
SELECT add_compression_policy('fact_asset_prices', INTERVAL '30 days', if_not_exists => TRUE);
SELECT add_compression_policy('fact_macro_data', INTERVAL '30 days', if_not_exists => TRUE);

---------------------------------------------------------
-- ANALİTİK GÖRÜNÜM VE FONKSİYONLAR
---------------------------------------------------------
CREATE OR REPLACE VIEW v_asset_daily_returns AS
WITH lag_prices AS (
    SELECT 
        timestamp,
        asset_id,
        adj_close,
        LAG(adj_close) OVER (PARTITION BY asset_id ORDER BY timestamp) AS prev_adj_close
    FROM fact_asset_prices
)
SELECT 
    f.timestamp,
    a.ticker,
    a.name,
    f.adj_close,
    CASE 
        WHEN l.prev_adj_close IS NULL OR l.prev_adj_close = 0 THEN 0
        ELSE ((f.adj_close - l.prev_adj_close) / l.prev_adj_close) * 100.0
    END AS daily_return
FROM fact_asset_prices f
JOIN dim_assets a ON f.asset_id = a.asset_id
LEFT JOIN lag_prices l ON f.timestamp = l.timestamp AND f.asset_id = l.asset_id;

CREATE OR REPLACE VIEW v_macro_changes AS
WITH lag_macro AS (
    SELECT 
        timestamp,
        indicator_id,
        value,
        LAG(value) OVER (PARTITION BY indicator_id ORDER BY timestamp) AS prev_value
    FROM fact_macro_data
)
SELECT 
    lm.timestamp,
    mi.indicator_code,
    mi.name,
    lm.value AS current_value,
    lm.value - lm.prev_value AS absolute_change,
    CASE 
        WHEN lm.prev_value = 0 OR lm.prev_value IS NULL THEN 0
        ELSE ((lm.value - lm.prev_value) / ABS(lm.prev_value)) * 100.0
    END AS pct_change
FROM lag_macro lm
JOIN dim_macro_indicators mi ON lm.indicator_id = mi.indicator_id;

CREATE OR REPLACE FUNCTION get_rolling_asset_metrics(p_ticker VARCHAR(15), p_window_days INT)
RETURNS TABLE (
    calc_date TIMESTAMPTZ,
    ticker VARCHAR(15),
    adj_close NUMERIC(15, 6),
    daily_return NUMERIC(15, 6),
    rolling_sma NUMERIC(15, 6),
    rolling_volatility NUMERIC(15, 6)
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    WITH asset_returns AS (
        SELECT r.timestamp, r.ticker, r.adj_close, r.daily_return FROM v_asset_daily_returns r WHERE r.ticker = p_ticker
    )
    SELECT 
        ar.timestamp AS calc_date,
        ar.ticker,
        ar.adj_close,
        ar.daily_return::NUMERIC(15, 6),
        AVG(ar.adj_close) OVER (ORDER BY ar.timestamp ROWS BETWEEN (p_window_days - 1) PRECEDING AND CURRENT ROW)::NUMERIC(15, 6) AS rolling_sma,
        STDDEV(ar.daily_return) OVER (ORDER BY ar.timestamp ROWS BETWEEN (p_window_days - 1) PRECEDING AND CURRENT ROW)::NUMERIC(15, 6) AS rolling_volatility
    FROM asset_returns ar
    ORDER BY ar.timestamp;
END;
$$;

CREATE OR REPLACE FUNCTION calculate_asset_macro_correlation(p_ticker VARCHAR(15), p_indicator_code VARCHAR(30), p_start_date TIMESTAMPTZ, p_end_date TIMESTAMPTZ)
RETURNS NUMERIC(8, 4) LANGUAGE plpgsql AS $$
DECLARE v_correlation NUMERIC(8, 4);
BEGIN
    SELECT corr(ar.daily_return, mc.pct_change)::NUMERIC(8, 4) INTO v_correlation
    FROM v_asset_daily_returns ar JOIN v_macro_changes mc ON ar.timestamp = mc.timestamp
    WHERE ar.ticker = p_ticker AND mc.indicator_code = p_indicator_code AND ar.timestamp BETWEEN p_start_date AND p_end_date;
    RETURN COALESCE(v_correlation, 0.0000);
END;
$$;