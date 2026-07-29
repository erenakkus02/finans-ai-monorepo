# Orchestrated Financial ETL Pipeline with Apache Airflow & Polars

A production-grade, automated data ingestion pipeline that fetches currency exchange rates from the European Central Bank (ECB) and corporate filing metadata from the US Securities and Exchange Commission (SEC EDGAR) JSON API. Orchestrated with **Apache Airflow** and processed using the high-performance, multi-threaded **Polars** engine.

## 🏗️ Architecture & Pipeline Flow
This project runs entirely inside a containerized Docker network:

```
+-----------------------------------------------------------------+
|                         Docker Network                          |
|                                                                 |
|  +--------------------------+     +--------------------------+  |
|  |    Apache Airflow        |     |  TimescaleDB PostgreSQL  |  |
|  |  (financial_dag)         |---->|  (financial_db)          |  |
|  |                          |     |  Port: 5432 (Internal)   |  |
|  +--------------------------+     +------------+-------------+  |
+------------------------------------------------|----------------+
                                                 | (Port Binding)
                                                 v
                                        Exposed to Host on
                                        Port 5433 (pgAdmin)
```

1. **Orchestrator (Airflow):** The `financial_etl_orchestrator` DAG executes daily. It runs two parallel extraction pipelines.
2. **Extraction & Transformation (Polars):**
   - **Forex rates:** XML data is downloaded from ECB, parsed, and converted to a `pl.DataFrame` mapping time, base currency ('EUR'), quote currency, and rate.
   - **SEC Submissions:** Submissions JSON is retrieved, filtered for `10-K` (annual) and `10-Q` (quarterly) filings, mapped to CIK keys, and converted to a `pl.DataFrame`.
3. **Database Load:** Rows are converted to tuples (`df.select().rows()`) and loaded into their respective fact tables (`fact_forex_rates`, `fact_sec_filings`) via parameterized bulk inserts (`execute_batch`).

---

## 🚀 Running the Pipeline

### 1. Start the Docker Stack
Make sure Docker Desktop is running. Spin up the Airflow and TimescaleDB containers:

```bash
cd project-2-financial-etl-pipeline
docker compose up -d
```

*Note: The Airflow container will automatically download and install additional requirements (`polars`, `pyarrow`, `requests`, `python-dotenv`) at startup using the `_PIP_ADDITIONAL_REQUIREMENTS` hook.*

### 2. Retrieve Admin Credentials
Get the generated password for the `admin` user from the container logs:

```bash
docker logs financial-airflow
```

### 3. Trigger DAG in Web UI
1. Navigate to the Airflow console at `http://localhost:8080`.
2. Log in using `admin` and the retrieved password.
3. Toggle the `financial_etl_orchestrator` DAG to **Active**.
4. Click **Trigger DAG** (Play button) to execute the tasks manually.

---

## 🧪 Running the Unit Tests
Run the test suite using pytest to assert that the parsers and filtering logic operate correctly without throwing errors, using localized mock datasets to avoid calling the live APIs during testing:

```bash
# Navigate to the project directory and run via the local virtual environment
.venv\Scripts\python.exe -m pytest tests/
```
