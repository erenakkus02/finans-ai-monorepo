-- 03_stored_procedures.sql: Financial analytical views, window functions, and PL/pgSQL analytics.

---------------------------------------------------------
-- 1. VIEW: Daily Asset Returns
---------------------------------------------------------
-- Calculates daily returns using the window function LAG.
-- Daily Return % = 100 * (Price_t - Price_t-1) / Price_t-1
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

---------------------------------------------------------
-- 2. VIEW: Macroeconomic Indicator Changes
---------------------------------------------------------
-- Calculates the rate of change or absolute difference for macroeconomic factors.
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

---------------------------------------------------------
-- 3. FUNCTION: Rolling Financial Metrics (SMA & Volatility)
---------------------------------------------------------
-- Returns rolling indicators for a specific asset over a given window.
-- Uses advanced SQL window frames: ROWS BETWEEN (N-1) PRECEDING AND CURRENT ROW.
CREATE OR REPLACE FUNCTION get_rolling_asset_metrics(
    p_ticker VARCHAR(15),
    p_window_days INT
)
RETURNS TABLE (
    calc_date TIMESTAMPTZ,
    ticker VARCHAR(15),
    adj_close NUMERIC(15, 6),
    daily_return NUMERIC(15, 6),
    rolling_sma NUMERIC(15, 6),
    rolling_volatility NUMERIC(15, 6)
) 
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    WITH asset_returns AS (
        SELECT 
            r.timestamp,
            r.ticker,
            r.adj_close,
            r.daily_return
        FROM v_asset_daily_returns r
        WHERE r.ticker = p_ticker
    )
    SELECT 
        ar.timestamp AS calc_date,
        ar.ticker,
        ar.adj_close,
        ar.daily_return::NUMERIC(15, 6),
        -- Rolling Simple Moving Average (SMA)
        AVG(ar.adj_close) OVER (
            ORDER BY ar.timestamp 
            ROWS BETWEEN (p_window_days - 1) PRECEDING AND CURRENT ROW
        )::NUMERIC(15, 6) AS rolling_sma,
        -- Rolling Volatility (Sample Standard Deviation of daily returns)
        STDDEV(ar.daily_return) OVER (
            ORDER BY ar.timestamp 
            ROWS BETWEEN (p_window_days - 1) PRECEDING AND CURRENT ROW
        )::NUMERIC(15, 6) AS rolling_volatility
    FROM asset_returns ar
    ORDER BY ar.timestamp;
END;
$$;

---------------------------------------------------------
-- 4. FUNCTION: Asset vs Macro Correlation
---------------------------------------------------------
-- Calculates the Pearson correlation coefficient (corr) between an asset's daily returns
-- and a macro indicator's daily percent change over a specific date range.
CREATE OR REPLACE FUNCTION calculate_asset_macro_correlation(
    p_ticker VARCHAR(15),
    p_indicator_code VARCHAR(30),
    p_start_date TIMESTAMPTZ,
    p_end_date TIMESTAMPTZ
)
RETURNS NUMERIC(8, 4)
LANGUAGE plpgsql
AS $$
DECLARE
    v_correlation NUMERIC(8, 4);
BEGIN
    SELECT corr(ar.daily_return, mc.pct_change)::NUMERIC(8, 4)
    INTO v_correlation
    FROM v_asset_daily_returns ar
    JOIN v_macro_changes mc ON ar.timestamp = mc.timestamp
    WHERE ar.ticker = p_ticker
      AND mc.indicator_code = p_indicator_code
      AND ar.timestamp BETWEEN p_start_date AND p_end_date;
      
    RETURN COALESCE(v_correlation, 0.0000);
END;
$$;
