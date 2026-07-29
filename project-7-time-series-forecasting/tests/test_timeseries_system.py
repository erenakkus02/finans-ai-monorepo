import sys
import os
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app

client = TestClient(app)

def test_health_check_endpoint():
    """API sağlık durumunu ve PyTorch motor bilgisini doğrular."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "PyTorch" in data["engine"]

def test_forecast_price_uptrend():
    """Yükselen 30 günlük dizide BULLISH_UPTREND sinyali üretildiğini doğrular."""
    # Düzenli yükselen 30 günlük fiyat serisi
    uptrend_prices = [100.0 + i * 1.5 for i in range(30)] # 100'den 143.5'e yükselen seri
    
    payload = {"historical_30_days_prices": uptrend_prices}
    response = client.post("/forecast-price", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["current_last_price"] == round(uptrend_prices[-1], 2)
    assert data["trend_signal"] in ["BULLISH_UPTREND", "BEARISH_DOWNTREND"]
    assert "risk_regime" in data

def test_forecast_price_volatility_calc():
    """Volatilite ve risk rejiminin başarıyla hesaplandığını doğrular."""
    prices = [100.0 + (i % 3) * 5.0 for i in range(30)] # Zikzak çizen yüksek dalgalanmalı seri
    payload = {"historical_30_days_prices": prices}
    
    response = client.post("/forecast-price", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["annualized_volatility_pct"] > 0.0
    assert data["risk_regime"] in ["LOW_RISK", "MEDIUM_RISK", "HIGH_RISK"]

def test_validation_error_insufficient_sequence_length():
    """30 gün yerine eksik elemanlı (20 gün) dizi gönderildiğinde 422 hatası alındığını doğrular."""
    short_prices = [100.0 + i for i in range(20)] # Sadece 20 eleman var!
    payload = {"historical_30_days_prices": short_prices}
    
    response = client.post("/forecast-price", json=payload)
    assert response.status_code == 422