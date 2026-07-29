# Financial Time Series Forecasting & Volatility Modeling (PyTorch LSTM)

An enterprise-grade financial time-series forecasting microservice for asset prices and market volatility. Combines **Augmented Dickey-Fuller (ADF) Stationarity Testing**, **30-Day Sliding Lookback Windows**, **PyTorch LSTM Deep Learning**, **ARIMA Statistical Benchmarking**, **Volatility Risk Regime Classification**, and **FastAPI** REST serving.

## 🚀 Key Features
1. **PyTorch LSTM Neural Network**: 2-layer Recurrent Neural Network trained using Adam optimizer and MSE loss on 30-day sliding lookback sequences.
2. **ADF Stationarity Testing**: Evaluates stationarity ($p < 0.05$) proving raw prices are non-stationary while log returns are stationary.
3. **Statistical ARIMA Benchmark**: Benchmarks PyTorch LSTM against ARIMA(1,1,1), achieving a 2x lower RMSE ($12.82 vs $26.53).
4. **Volatility Risk Engine**: Computes 20-day annualized volatility ($\sigma_{\text{daily}} \times \sqrt{252}$) and classifies market risk regimes (`LOW_RISK`, `MEDIUM_RISK`, `HIGH_RISK`).
5. **FastAPI Microservice**: Serves `/forecast-price` returning target 31st-day price, expected return %, directional trend signal (`BULLISH_UPTREND`), and volatility risk regime.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

### 2. Generate Market Time Series Dataset
```bash
.venv\Scripts\python.exe src/market_timeseries_dataset.py
```

### 3. Run Preprocessor & ADF Stationarity Test
```bash
.venv\Scripts\python.exe src/timeseries_preprocessor.py
```

### 4. Run PyTorch LSTM Training & ARIMA Benchmark
```bash
.venv\Scripts\python.exe src/lstm_forecaster.py
```

### 5. Run Volatility Engine Test
```bash
.venv\Scripts\python.exe src/volatility_engine.py
```

### 6. Launch FastAPI REST Microservice
```bash
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
*Access interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`.*

### 7. Execute Unit Test Suite
```bash
.venv\Scripts\python.exe -m pytest tests/
```
