import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "dbip")))

from app import app
from dbip.data.feature_store import DBIPFeatureStore
from dbip.models.unified_engine import UnifiedFinancialAIEngine
from dbip.trading.pro_trading_suite import ProTradingSuite
from dbip.agent.ai_router import FinancialAIAgentRouter

client = TestClient(app)

def test_health_endpoint():
    """1. REST API Sağlık Ucu Kontrolü"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_docker_timescaledb_connection():
    """2. Docker TimescaleDB PostgreSQL Port 5433 Bağlantı ve SQL Kontrolü"""
    store = DBIPFeatureStore()
    cust = store.get_customer_from_sql(101)
    assert cust["customer_id"] == 101
    assert "credit_score" in cust

def test_multi_asset_yfinance_feed():
    """3. Çoklu Piyasa Canlı Veri Akış Kontrolü"""
    store = DBIPFeatureStore()
    for symbol in ["BTC-USD", "NVDA", "AAPL", "GC=F"]:
        df = store.fetch_live_market_feed(symbol, period="5d")
        assert not df.empty
        assert "close" in df.columns

def test_unified_ai_engine_dynamic_predict():
    """4. Dinamik Yapay Zeka Motoru Testi (Credit, Fraud, Churn, LSTM, Markowitz, Backtest)"""
    engine = UnifiedFinancialAIEngine()
    
    # Kredi Risk Testi
    credit_res = engine.predict_credit_risk(0.40, 700, 80000)
    assert credit_res["decision"] in ["APPROVED", "REVIEW", "REJECTED"]

    # Fraud Testi
    fraud_res = engine.predict_fraud(12000.0, speed_kmh=600.0)
    assert fraud_res["decision"] == "DECLINE"

    # Customer Churn Testi
    churn_res = engine.predict_customer_churn(24, 120.0, 45)
    assert churn_res["churn_probability_pct"] > 0.0

    # Dynamic LSTM Tahmin Testi
    lstm_res = engine.predict_future_price(current_price=340.08, history_prices=[320.0 + i*0.5 for i in range(30)])
    assert lstm_res["target_31st_day_price"] > 0.0

    # Dynamic Markowitz Optimizasyonu Testi
    quant_res = engine.optimize_portfolio(['BTC-USD', 'ETH-USD', 'NVDA', 'AAPL'], capital_dollar=1000000.0)
    assert quant_res["sharpe_ratio"] != 0.0

    # Algo Backtest Testi
    back_res = engine.backtest_strategy([100.0 + i*0.5 for i in range(50)])
    assert back_res["total_trades"] >= 0

def test_ai_agent_router_multi_intent():
    """5. Otonom AI Ajanı Niyet Ayrıştırma ve Tool Calling Kontrolü"""
    agent = FinancialAIAgentRouter()
    
    q1 = agent.process_query("Ahmet Bey'in kredi risk skoru nedir?")
    assert q1["intent"] == "CREDIT_RISK"

    q2 = agent.process_query("1 Milyon Dolar portföy kur")
    assert q2["intent"] == "PORTFOLIO_OPTIMIZATION"

def test_pro_trading_suite_position_size_and_paper_wallet():
    """6. Pro-Trader Suite %1 Risk Lot Hesabı ve Canlı Sanal Cüzdan Kontrolü"""
    suite = ProTradingSuite()
    
    pos = suite.calculate_position_size(capital=100000.0, entry_price=100.0, stop_loss_price=95.0)
    assert pos["recommended_units"] > 0

    trade = suite.execute_paper_trade("BTC-USD", "BUY", units=1, price=63000.0)
    assert trade["remaining_cash"] < 100000.0