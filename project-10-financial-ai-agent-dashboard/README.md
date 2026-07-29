# 💎 Digital Banking Intelligence Platform (DBIP) Capstone

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Docker](https://img.shields.io/badge/Docker-TimescaleDB-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Service-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

> **Enterprise-Grade 10-in-1 Financial Artificial Intelligence, Algorithmic Quant Trading & Banking Risk Intelligence Platform.**

DBIP combines 10 high-performance financial AI sub-systems into a unified monorepo powered by **PyTorch Deep Learning**, **Scipy SLSQP Markowitz Quant Optimization**, **LightGBM & XGBoost Scorecards**, **FinBERT Sentiment Analysis**, and a **7/24 Live Docker TimescaleDB Data Streamer**.

---

## 🏛️ System Architecture

```mermaid
graph TD
    subgraph Live Data Pipeline
        A[7/24 Background Daemon] -->|Yahoo Finance & Live Feeds| B[(Docker TimescaleDB Port 5433)]
        B --> C[DBIP Feature Store]
    end

    subgraph Unified AI Engine
        C --> D[Credit Risk Scorecard LightGBM]
        C --> E[Fraud Detection XGBoost]
        C --> F[Customer Churn & CLTV Audit]
        C --> G[FinBERT News NLP & KAP Streamer]
        C --> H[PyTorch LSTM Price Forecasting]
        C --> I[Markowitz Quant SLSQP Engine]
        C --> J[Algorithmic Backtesting Robot]
    end

    subgraph Glassmorphic UI & API Layer
        D & E & F & G & H & I & J --> K[Semrush / DexVision Glassmorphism UI]
        D & E & F & G & H & I & J --> L[FastAPI Microservice Engine]
    end
```

---

## 🚀 Key Modules & Capabilities

### 1. 📰 Live KAP & Global Breaking News Marquee (`Live KAP Feed`)
- Streams real-time financial disclosures from **KAP (Kamuyu Aydınlatma Platformu)**, Bloomberg Crypto, and Nasdaq.
- Integrates **FinBERT NLP Sentiment Classifier** calculating live Composite Sentiment Index (CSI) scores (`BULLISH 🚀🟢`, `NEUTRAL ⚖️🟡`, `BEARISH 📉🔴`).

### 2. 🔥 Multi-Market Pearson Correlation Heatmap (`px.imshow`)
- Computes pairwise Pearson correlation matrices across:
  - 🪙 **Crypto Currencies** (`BTC`, `ETH`, `SOL`, `AVAX`, `XRP`...)
  - 🇹🇷 **BİST 100 Giants** (`THYAO`, `GARAN`, `ASELS`, `KCHOL`...)
  - 🇺🇸 **US Tech Stocks** (`NVDA`, `AAPL`, `MSFT`, `TSLA`...)
  - 🥇 **Commodities & Forex** (`Gold`, `Silver`, `Oil`, `USD/TRY`...)

### 3. 💼 Markowitz Quant SLSQP AI Engine (`scipy.optimize`)
- Solves dynamic Sharpe ratio maximization over 150+ asset universe.
- Computes asymmetric risk-weighted allocations (e.g. NVDA %24.5, THYAO %18.2, BTC %14.8) and scales 1-Day 95% VaR Dollar risk limits directly with total capital.

### 4. 📈 Position & Live Signal Trading Terminal
- Interactive Candlestick (OHLC) and Volume Bar charts powered by Plotly.
- Live PyTorch LSTM 30-day target price projections and AI trading signal cards (`STRONG BUY`, `HOLD`, `STRONG SELL`).

### 5. 🛡️ Credit Risk & Fraud Sentinel
- **LightGBM Credit Scorecard:** Evaluates Debt-to-Income (DTI), FICO Credit Scores, and Annual Income.
- **XGBoost Fraud Engine:** Detects anomalous transaction amounts and velocity indicators.

---

## 📂 Monorepo Folder Structure

```
project-10-financial-ai-agent-dashboard/
├── data/                             # Raw & synthetic financial tick datasets
│   ├── customer_credit_risk_dataset.csv
│   └── financial_market_ticks.csv
├── models/                           # Trained PyTorch & Scikit-Learn model artifacts
│   ├── credit_risk_lightgbm.pkl
│   ├── fraud_xgboost_model.pkl
│   └── pytorch_lstm_model.pth
├── src/
│   ├── dashboard_app.py              # Main Executive Streamlit Glassmorphism UI
│   └── dbip/                         # Core Python Monorepo Package
│       ├── agent/                    # NLP Financial Router & Intent Parsing
│       ├── data/                     # TimescaleDB FeatureStore & 7/24 Market Daemon
│       ├── models/                   # Unified AI Engine (LSTM, Markowitz, LightGBM)
│       ├── trading/                  # Position Sizing & Pro Trading Suite
│       └── ui/                       # Ultra-Premium Glassmorphism Theme CSS
├── tests/
│   └── test_dbip_system.py           # Automated Pytest Suite (6/6 Passing)
├── CHEATSHEET.md                     # Quick Reference & Terminal Commands
├── docker-compose.yml                # Docker TimescaleDB Configuration
└── requirements.txt                  # Python Project Dependencies
```

---

## ⚡ Quick Start Guide

### 1. Prerequisites & Virtual Environment Setup
```powershell
# Clone the repository
git clone https://github.com/your-username/digital-banking-intelligence-platform.git
cd digital-banking-intelligence-platform

# Create & activate virtual environment
python -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Start Docker TimescaleDB (Port 5433)
```powershell
docker-compose up -d
```

### 3. Launch Services (3 Terminal Setup)

#### 🟢 Terminal 1: 7/24 Live Market Daemon
```powershell
.venv\Scripts\activate
python src/dbip/data/background_market_daemon.py
```

#### 🌐 Terminal 2: Streamlit Executive AI Dashboard
```powershell
.venv\Scripts\activate
python -m streamlit run src/dashboard_app.py
```
*Access UI at:* `http://localhost:8501`

#### ⚡ Terminal 3: FastAPI Backend Microservice
```powershell
.venv\Scripts\activate
python -m uvicorn app:app --app-dir src --reload
```
*Access API Swagger docs at:* `http://localhost:8000/docs`

---

## 🧪 Automated Testing

Run the full automated test suite verifying all 10 financial AI modules:

```powershell
pytest tests/test_dbip_system.py -v
```

```
======================== 6 passed, 2 warnings in 6.32s ========================
```

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<p center>
  <strong>Digital Banking Intelligence Platform (DBIP)</strong> • Enterprise Financial AI Engineering
</p>
