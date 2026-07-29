import sys
import os
from fastapi.testclient import TestClient

# Python'ın arama yoluna src klasörünü ekliyoruz ki app.py dosyasını import edebilsin
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# pyrefly: ignore [missing-import]
from app import app

# FastAPI test istemcisini oluşturuyoruz
client = TestClient(app)

def test_health_endpoint():
    """
    API'nin sağlık durumunun sağlıklı döndüğünü test eder.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_predict_approved_scenario():
    """
    Düşük riskli bir başvurunun onaylandığını (APPROVED) test eder.
    """
    low_risk_applicant = {
        'age': 45,
        'income': 150000,
        'emp_length': 10,
        'loan_amount': 20000,
        'debt_to_income': 10.0,
        'credit_history_length': 15,
        'historical_defaults': 0,
        'loan_intent': 'VENTURE'
    }
    
    response = client.post("/predict", json=low_risk_applicant)
    assert response.status_code == 200
    
    data = response.json()
    assert "probability_of_default" in data
    assert "credit_score" in data
    assert data["decision"] == "APPROVED"
    assert data["credit_score"] >= 700
    assert "shap_contributions" in data

def test_predict_rejected_scenario():
    """
    Yüksek riskli bir başvurunun reddedildiğini (REJECTED) test eder.
    """
    high_risk_applicant = {
        'age': 25,
        'income': 30000,
        'emp_length': 1,
        'loan_amount': 25000,
        'debt_to_income': 65.0,
        'credit_history_length': 2,
        'historical_defaults': 2,
        'loan_intent': 'MEDICAL'
    }
    
    response = client.post("/predict", json=high_risk_applicant)
    assert response.status_code == 200
    
    data = response.json()
    assert data["decision"] == "REJECTED"
    assert data["credit_score"] < 500

def test_pydantic_validation_error():
    """
    18 yaşından küçük bir başvuru yapıldığında Pydantic'in
    isteyi 422 hatasıyla engellediğini test eder.
    """
    invalid_applicant = {
        'age': 15, # Yaş sınırı en az 18 olmalıydı!
        'income': 50000,
        'emp_length': 2,
        'loan_amount': 10000,
        'debt_to_income': 20.0,
        'credit_history_length': 1,
        'historical_defaults': 0,
        'loan_intent': 'PERSONAL'
    }
    
    response = client.post("/predict", json=invalid_applicant)
    # 422: Unprocessable Entity (Veri doğrulama hatası)
    assert response.status_code == 422