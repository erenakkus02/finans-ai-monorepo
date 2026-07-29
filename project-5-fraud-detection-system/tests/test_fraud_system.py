import sys
import os
from fastapi.testclient import TestClient

# Python'ın arama yoluna src klasörünü ekliyoruz
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app

# FastAPI test istemcisini oluşturuyoruz
client = TestClient(app)

def test_health_check_endpoint():
    """
    API'nin sağlık durumunu ve hibrit motor bilgilerini doğrulayan test.
    """
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "engine" in data

def test_score_transaction_approve():
    """
    Normal günlük harcamanın APPROVE (Onaylandı) kararı aldığını doğrulayan test.
    """
    payload = {
        'tx_amount': 25.0,
        'avg_amount_30d': 30.0,
        'amount_ratio': 0.83,
        'tx_during_last_hour': 0,
        'distance_from_home_km': 2.5,
        'time_since_last_tx_min': 180.0,
        'speed_kmh': 0.83,
        'tx_hour': 14,
        'is_international': 0
    }
    response = client.post("/score-transaction", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["verdict"] == "APPROVE"
    assert data["risk_level"] == "LOW"
    assert data["fraud_probability"] < 0.30

def test_score_transaction_decline_hard_rule():
    """
    Fiziksel olarak imkansız işlem hızında DECLINE kararı alındığını doğrulayan test.
    """
    payload = {
        'tx_amount': 1500.0,
        'avg_amount_30d': 50.0,
        'amount_ratio': 30.0,
        'tx_during_last_hour': 4,
        'distance_from_home_km': 800.0,
        'time_since_last_tx_min': 5.0,
        'speed_kmh': 9600.0,
        'tx_hour': 3,
        'is_international': 1
    }
    response = client.post("/score-transaction", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["verdict"] == "DECLINE"
    assert data["risk_level"] == "EXTREME"
    assert "Hard Rule Violation" in data["reason"]

def test_score_transaction_flag_review():
    """
    Gece saatinde uluslararası yüksek tutarlı harcamanın FLAG_FOR_REVIEW kararı aldığını doğrulayan test.
    """
    payload = {
        'tx_amount': 300.0,
        'avg_amount_30d': 50.0,
        'amount_ratio': 6.0,
        'tx_during_last_hour': 1,
        'distance_from_home_km': 50.0,
        'time_since_last_tx_min': 60.0,
        'speed_kmh': 50.0,
        'tx_hour': 2,
        'is_international': 1
    }
    response = client.post("/score-transaction", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["verdict"] in ["FLAG_FOR_REVIEW", "DECLINE"]

def test_validation_error_negative_amount():
    """
    Negatif harcama tutarı gönderildiğinde Pydantic'in 422 hatası döndüğünü doğrulayan test.
    """
    payload = {
        'tx_amount': -50.0, # Tutarsız negatif harcama!
        'avg_amount_30d': 50.0,
        'amount_ratio': 1.0,
        'tx_during_last_hour': 0,
        'distance_from_home_km': 5.0,
        'time_since_last_tx_min': 60.0,
        'speed_kmh': 5.0,
        'tx_hour': 12,
        'is_international': 0
    }
    response = client.post("/score-transaction", json=payload)
    assert response.status_code == 422