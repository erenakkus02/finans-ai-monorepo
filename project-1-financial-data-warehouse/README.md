# Financial Data Warehouse & SQL Analytics

A production-grade, optimized financial data warehouse designed for institutional portfolio tracking and macroeconomic risk analysis. Built on top of **PostgreSQL** with support for advanced SQL analytics including window functions, cumulative tables, stored procedures, and custom correlation functions.

## 🏗️ Architecture & Schema Design
This project utilizes a hybrid **Star Schema** pattern optimized for time-series querying:

```
                      +-----------------------------+
                      |   dim_macro_indicators      |
                      | --------------------------- |
                      |  indicator_id (PK)          |
                      |  indicator_code (Unique)    |
                      |  name, source, frequency    |
                      +--------------+--------------+
                                     |
                                     | (1:N)
                                     v
+-----------------------+     +------+--------------+     +-----------------------+
|      dim_assets       |     |   fact_macro_data   |     |   fact_asset_prices   |
| --------------------- |     | ------------------- |     | --------------------- |
|  asset_id (PK)        |---->|  timestamp (PK)     |<----|  timestamp (PK)       |
|  ticker (Unique)      | (1:N)|  indicator_id (PK)  |     |  asset_id (PK, FK)    |
|  name, sector, class  |     |  value              |     |  open, high, low      |
+-----------------------+     +---------------------+     |  close, adj_close, vol|
                                                          +-----------------------+
```

### Dimension Tables
- **`dim_assets`**: Stores metadata for tracked tickers (Apple, Microsoft, S&P 500 ETF, Gold).
- **`dim_macro_indicators`**: Stores metadata for macroeconomic factors tracked via FRED (10-Yr Yield, VIX Index, Federal Funds Rate, CPI Inflation).

### Fact Tables
- **`fact_asset_prices`**: Time-series store of asset metrics (Open, High, Low, Close, Adjusted Close, Volume).
- **`fact_macro_data`**: Time-series store of economic data points.

---

## 🚀 Getting Started

### 1. Requirements & Virtual Environment
Ensure Python 3.10+ and a local PostgreSQL instance are available. 

```bash
# Navigate to the project directory
cd project-1-financial-data-warehouse

# Create a virtual environment
python -m venv .venv

# Activate it (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Connection Settings
Configure database credentials in `.env`:
```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=financial_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
```

### 3. Initialize & Run ETL Ingestion
Run the database migrations and seed schemas, then trigger the Python ETL loader script to fetch historical data from Yahoo Finance and FRED APIs:

```bash
# Run schema and function migrations
python src/init_db.py

# Ingest historical asset prices & macroeconomic variables
python src/data_loader.py
```

### 4. Run Verification Suite
Run the test suite via pytest to verify connection stability, table seeding, and complex database analytics functionality:

```bash
python -m pytest tests/
```

---

## 📊 In-Database Analytics & Stored Procedures
Rather than executing compute-heavy analytical loops in Python, this warehouse leverages PostgreSQL query compiler optimization:

1. **`v_asset_daily_returns` (View)**: Utilizes `LAG` to calculate daily asset percentage returns:
   $$\text{Return}_t = 100 \times \frac{\text{AdjClose}_t - \text{AdjClose}_{t-1}}{\text{AdjClose}_{t-1}}$$
2. **`get_rolling_asset_metrics(ticker, window)` (Function)**: Utilizes window frames (`ROWS BETWEEN (N-1) PRECEDING AND CURRENT ROW`) to output Simple Moving Averages and rolling sample standard deviation (volatility).
3. **`calculate_asset_macro_correlation(ticker, indicator, start, end)` (Function)**: Correlates daily stock price returns against daily percentage changes in macroeconomic variables (such as checking Apple's sensitivity to VIX spikes) using the native aggregate `corr(Y, X)`.
