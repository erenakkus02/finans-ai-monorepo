# Algorithmic Trading & Backtesting Engine (Quant + FinBERT NLP)

An enterprise-grade algorithmic trading strategy and backtesting microservice. Combines **OHLCV Market Feed Data**, **Technical Indicators (RSI, MACD, Bollinger Bands, SMA 50/200)**, **FinBERT NLP News Sentiment Signals**, a realistic **Backtest Execution Simulation Engine** with broker commissions (0.1%), **Maximum Drawdown (MDD)**, **Profit Factor**, and **FastAPI** REST serving.

## 🚀 Key Features
1. **Technical Indicators Engine**: Computes 14-day RSI, MACD & Signal Line, 20-day 2-stddev Bollinger Bands, and SMA 50/200 Golden/Death Crosses.
2. **Hybrid Trading Strategy (Quant + NLP)**: Fuses quantitative price momentum with FinBERT news sentiment scores ($CSI \ge +0.15$) to generate `BUY (+1)`, `SELL (-1)`, and `HOLD (0)` orders.
3. **Backtest Simulation Engine**: Tracks portfolio equity curve ($100k to $136k), factoring in 0.1% trade fees and slippage.
4. **Risk & Performance Metrics**: Calculates Total Return %, Benchmark Return %, Maximum Drawdown (MDD 15.12%), Win Rate (44.12%), and Profit Factor (1.84).
5. **FastAPI Microservice**: Serves `/run-backtest` returning strategy performance reports in real time.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate Market Feed & News Sentiment Dataset
```bash
python src/market_feed_dataset.py
```

### 3. Compute Technical Indicators
```bash
python src/technical_indicators.py
```

### 4. Run Hybrid Signal Strategy Test
```bash
python src/hybrid_strategy.py
```

### 5. Run Backtest Simulation Engine
```bash
python src/backtest_engine.py
```

### 6. Launch FastAPI REST Microservice
```bash
python -m uvicorn app:app --app-dir src --reload
```
*Access interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`.*

### 7. Execute Unit Test Suite
```bash
python -m pytest tests/
```
