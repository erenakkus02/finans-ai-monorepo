import sys
import os
import pandas as pd
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app
# pyrefly: ignore [missing-import]
from technical_indicators import TechnicalIndicators

client = TestClient(app)

def test_health_check_endpoint():
    """API sağlık durumunu ve Trading motor bilgisini doğrular."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "Hybrid" in data["engine"]

def test_run_backtest_successful_execution():
    """Varsayılan parametrelerle backtest simülasyonunun kârla tamamlandığını doğrular."""
    payload = {
        "initial_capital": 100000.0,
        "commission_rate": 0.001,
        "rsi_buy_thresh": 45.0,
        "rsi_sell_thresh": 75.0,
        "csi_thresh": 0.15
    }
    response = client.post("/run-backtest", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["final_capital"] > 100000.0
    assert data["profit_factor"] > 1.0
    assert data["total_trades_executed"] > 0

def test_run_backtest_custom_capital():
    """Farklı sermaye ($250.000) ile backtest motorunun doğru çalıştığını doğrular."""
    capital = 250000.0
    payload = {
        "initial_capital": capital,
        "commission_rate": 0.001
    }
    response = client.post("/run-backtest", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["initial_capital"] == capital
    assert data["final_capital"] > capital

def test_indicator_rsi_bounds():
    """RSI indikatörünün 0 ile 100 arasında kaldığını doğrular."""
    train_df = pd.read_csv("data/train_market_feed.csv")
    df_ind = TechnicalIndicators.add_rsi(train_df)
    
    valid_rsi = df_ind['rsi_14'].dropna()
    assert (valid_rsi >= 0.0).all()
    assert (valid_rsi <= 100.0).all()

def test_validation_error_negative_capital():
    """Negatif sermaye gönderildiğinde 422 hatası alındığını doğrular."""
    payload = {
        "initial_capital": -1000.0, # Geçersiz negatif sermaye!
        "commission_rate": 0.001
    }
    response = client.post("/run-backtest", json=payload)
    assert response.status_code == 422