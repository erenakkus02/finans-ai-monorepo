# MASTER CHEATSHEET - Complete 10-Project Financial AI Engineering Curriculum

---

## 🏛️ Project 10: Digital Banking Intelligence Platform (DBIP) [Grand Capstone]
- **Monorepo Root:** `c:\Users\akkus\OneDrive\Desktop\finans\project-10-financial-ai-agent-dashboard`
- **Architecture:** Monorepo package (`src/dbip/`) unifying all 9 previous projects.
- **UI Design:** Semrush / DexVision / TradingView / Binance hybrid executive dark glassmorphism dashboard.
- **Docker TimescaleDB Port:** `5433` (Container `financial-timescaledb`, DB `postgres`, Pass `erenakkus02`).
- **7/24 Daemon:** `python src/dbip/data/background_market_daemon.py` (Streams 150+ global tickers).
- **Streamlit App:** `python -m streamlit run src/dashboard_app.py` (`http://localhost:8501`).
- **FastAPI Service:** `python -m uvicorn app:app --app-dir src --reload` (`http://localhost:8000/docs`).
- **Pytest Verification:** `python -m pytest tests/test_dbip_system.py` (6/6 Passed in 6.07s).

---

## 📊 Summary of Projects 1 - 9
1. **Project 1 - Financial Data Warehouse:** Docker TimescaleDB, hypertable schemas, chunking policies.
2. **Project 2 - Airflow + Polars ETL Pipeline:** Automated daily ETL streaming, Polars high-performance transforms.
3. **Project 3 - Credit Risk Scoring Engine:** LightGBM, Optuna hyperparameter tuning, SHAP explainability, Basel III PD scorecards.
4. **Project 4 - Financial Sentiment Analysis:** FinBERT Transformer NLP, PyTorch fine-tuning, Composite Sentiment Index (CSI).
5. **Project 5 - Fraud Detection System:** XGBoost, Isolation Forest anomaly detection, SMOTE balancing, MLflow tracking.
6. **Project 6 - Customer Churn & Lifetime Value:** K-Means clustering, Kaplan-Meier survival curves, CoxPH hazard ratios, CatBoost.
7. **Project 7 - Financial Time Series Forecasting:** PyTorch LSTM deep neural network vs ARIMA baselines.
8. **Project 8 - Quantitative Portfolio Optimization:** Markowitz Mean-Variance MPT, SLSQP optimization ($\boldsymbol{\Sigma}$ covariance), Value at Risk (VaR).
9. **Project 9 - Algorithmic Trading & Backtesting Engine:** Custom backtesting engine, SMA/RSI vectorization, Sharpe & Max Drawdown analytics.
