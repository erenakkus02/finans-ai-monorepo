import sys
import os
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app

client = TestClient(app)

def test_health_check_endpoint():
    """API sağlık durumunu ve Markowitz motor bilgisini doğrular."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "Markowitz" in data["engine"]

def test_optimize_portfolio_weights_sum():
    """Hisse ağırlık yüzdelerinin toplamının tam %100 yaptığını doğrular."""
    payload = {
        "capital_dollar": 1000000.0,
        "risk_free_rate": 0.05
    }
    response = client.post("/optimize-portfolio", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    weights_dict = data["max_sharpe_portfolio"]["weights_pct"]
    total_weight = sum(weights_dict.values())
    
    # Tolerans dahilinde toplamın %100 yaptığını doğrulayalım (99.9% - 100.1%)
    assert abs(total_weight - 100.0) < 0.2

def test_optimize_portfolio_dollar_allocation():
    """Hisselere ayrılan Dolar tutarlarının ana sermayeye eşit olduğunu doğrular."""
    capital = 500000.0 # 500 Bin Dolar Sermaye
    payload = {
        "capital_dollar": capital,
        "risk_free_rate": 0.05
    }
    response = client.post("/optimize-portfolio", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    allocated_dict = data["max_sharpe_portfolio"]["allocated_dollar"]
    total_allocated = sum(allocated_dict.values())
    
    # Toplam dağıtılan tutar ana sermayeye eşit olmalıdır
    assert abs(total_allocated - capital) < 1.0

def test_var_cvar_risk_bounds():
    """VaR ve CVaR risk değerlerinin pozitif olduğunu ve CVaR > VaR ilişkisini doğrular."""
    payload = {
        "capital_dollar": 1000000.0,
        "risk_free_rate": 0.05
    }
    response = client.post("/optimize-portfolio", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    var_val = data["var_95_confidence_dollar"]
    cvar_val = data["cvar_95_confidence_dollar"]
    
    assert var_val > 0.0
    assert cvar_val > 0.0
    # Kriz anı felaket zararı (CVaR) her zaman olası maksimum zarardan (VaR) büyüktür
    assert cvar_val >= var_val

def test_validation_error_negative_capital():
    """Negatif sermaye gönderildiğinde 422 hatası alındığını doğrular."""
    payload = {
        "capital_dollar": -50000.0, # Geçersiz negatif sermaye!
        "risk_free_rate": 0.05
    }
    response = client.post("/optimize-portfolio", json=payload)
    assert response.status_code == 422