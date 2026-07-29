import sys
import os
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app

client = TestClient(app)

def test_health_check_endpoint():
    """API sağlık durumunu doğrular."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_analyze_customer_high_value():
    """Yüksek değerli şampiyon müşterinin VIP ikna önerisi aldığını doğrular."""
    payload = {
        "customer_id": "CUST_TEST_VIP",
        "age": 45,
        "tenure_months": 48,
        "balance": 150000.0,
        "num_products": 3,
        "has_credit_card": 1,
        "is_active_member": 1,
        "recency_days": 5.0,
        "frequency_year": 50,
        "monetary_value": 45000.0
    }
    response = client.post("/analyze-customer", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["cltv_36_months"] >= 5000.0
    assert "HIGH_PRIORITY" in data["retention_recommendation"]

def test_analyze_customer_low_value():
    """Düşük değerli müşterinin standart öneri aldığını doğrular."""
    payload = {
        "customer_id": "CUST_TEST_LOW",
        "age": 22,
        "tenure_months": 6,
        "balance": 500.0,
        "num_products": 1,
        "has_credit_card": 0,
        "is_active_member": 0,
        "recency_days": 120.0,
        "frequency_year": 2,
        "monetary_value": 100.0
    }
    response = client.post("/analyze-customer", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["cltv_36_months"] < 1500.0
    assert "LOW_PRIORITY" in data["retention_recommendation"]

def test_survival_timeline_monotonicity():
    """Sağkalım olasılıklarının zaman ilerledikçe azaldığını (monotonik düşüş) doğrular."""
    payload = {
        "customer_id": "CUST_TEST_SURV",
        "age": 35,
        "tenure_months": 24,
        "balance": 50000.0,
        "num_products": 2,
        "has_credit_card": 1,
        "is_active_member": 1,
        "recency_days": 15.0,
        "frequency_year": 20,
        "monetary_value": 15000.0
    }
    response = client.post("/analyze-customer", json=payload)
    assert response.status_code == 200
    
    timeline = response.json()["survival_timeline"]
    s6 = timeline["month_6_survival_prob"]
    s12 = timeline["month_12_survival_prob"]
    s24 = timeline["month_24_survival_prob"]
    s36 = timeline["month_36_survival_prob"]
    
    # Sağkalım olasılığı zaman geçtikçe düşmeli veya eşit olmalıdır
    assert s6 >= s12 >= s24 >= s36

def test_validation_error_invalid_age():
    """18 yaşından küçük yaş gönderildiğinde 422 hatası alındığını doğrular."""
    payload = {
        "customer_id": "CUST_INVALID",
        "age": 12, # Geçersiz yaş!
        "tenure_months": 12,
        "balance": 5000.0,
        "num_products": 1,
        "has_credit_card": 1,
        "is_active_member": 1,
        "recency_days": 10.0,
        "frequency_year": 10,
        "monetary_value": 5000.0
    }
    response = client.post("/analyze-customer", json=payload)
    assert response.status_code == 422