# Quantitative Portfolio Optimization & Risk Management Engine

An enterprise-grade quantitative portfolio optimization and risk management microservice for asset managers and hedge funds. Combines **Markowitz Modern Portfolio Theory (MPT)**, **Covariance Matrix Analytics**, **Sharpe Ratio Maximization** using `scipy.optimize`, **Monte Carlo Simulations (10,000 runs)**, **Value at Risk (VaR)** and **Conditional VaR (CVaR)** modeling, and **FastAPI** REST serving.

## 🚀 Key Features
1. **Markowitz Optimization Engine**: Solves for optimal asset weights using `scipy.optimize.minimize` (SLSQP solver) under constraints ($\sum w_i = 1.0, 0 \le w_i \le 1.0$).
2. **Sharpe Ratio Maximization**: Maximizes risk-adjusted excess returns ($E[R_p] - R_f) / \sigma_p$.
3. **Minimum Volatility Strategy**: Computes the global minimum variance portfolio for risk-averse investors.
4. **Value at Risk (VaR & CVaR) Engine**: Calculates 1-day 95% and 99% confidence Historical and Parametric VaR and Conditional VaR (Expected Shortfall) in Dollar terms.
5. **FastAPI Microservice**: Serves `/optimize-portfolio` returning weight breakdowns, dollar allocations, expected returns, volatilities, Sharpe ratios, and VaR risk bounds.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate Multi-Asset Price Dataset
```bash
python src/multi_asset_dataset.py
```

### 3. Run Portfolio Analytics Preprocessor
```bash
python src/portfolio_preprocessor.py
```

### 4. Run Markowitz Optimizer & Model Serialization
```bash
python src/markowitz_optimizer.py
```

### 5. Run VaR & CVaR Risk Engine Test
```bash
python src/var_risk_engine.py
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
