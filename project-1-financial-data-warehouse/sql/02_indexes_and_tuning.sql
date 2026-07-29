-- 02_indexes_and_tuning.sql: Indexes and TimescaleDB compression policies for optimization.

---------------------------------------------------------
-- ADDITIONAL INDEXES (Active for standard PostgreSQL)
---------------------------------------------------------

-- 1. Index for global time queries (e.g., getting all asset prices for a single day)
CREATE INDEX IF NOT EXISTS idx_asset_prices_time 
ON fact_asset_prices (timestamp DESC);

-- 2. Index for dim_assets filtering (fast sector-based or asset-class based aggregates)
CREATE INDEX IF NOT EXISTS idx_dim_assets_class 
ON dim_assets (asset_class);

CREATE INDEX IF NOT EXISTS idx_dim_assets_sector 
ON dim_assets (sector);

-- 3. Index for macro data time queries
CREATE INDEX IF NOT EXISTS idx_macro_data_time 
ON fact_macro_data (timestamp DESC);

---------------------------------------------------------
-- TIMESCALEDB COMPRESSION (Disabled for Standard PostgreSQL)
---------------------------------------------------------
/*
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
*/
