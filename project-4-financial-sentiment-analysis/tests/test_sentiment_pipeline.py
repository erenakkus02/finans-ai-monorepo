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
    API'nin sağlık durumunu ve model bilgilerini doğrulayan test.
    """
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model" in data

def test_single_headline_analysis_positive():
    """
    Tekil haber başlığı analizinin 'positive' etiket döndüğünü doğrulayan test.
    """
    payload = {
        "headline": "Nvidia quarterly revenue surges 50 percent beating Wall Street forecasts."
    }
    response = client.post("/analyze-headline", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["predicted_sentiment"] == "positive"
    assert data["confidence_score"] > 0.5
    assert "probabilities" in data

def test_signal_generation_buy():
    """
    Olumlu haberler gönderildiğinde BUY sinyali üretildiğini doğrulayan test.
    """
    payload = {
        "ticker": "NVDA",
        "custom_headlines": [
            "Nvidia launches groundbreaking AI microchip architecture.",
            "Record-breaking quarterly profit reported by Nvidia semiconductor division."
        ]
    }
    response = client.post("/generate-signal", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["trading_signal"] == "BUY"
    assert data["composite_sentiment_index"] >= 0.25

def test_signal_generation_sell():
    """
    Olumsuz haberler gönderildiğinde SELL sinyali üretildiğini doğrulayan test.
    """
    payload = {
        "ticker": "TSLA",
        "custom_headlines": [
            "Tesla recalls 500,000 vehicles due to critical steering failure.",
            "Tesla quarterly earnings collapse sharply as EV demand plummets."
        ]
    }
    response = client.post("/generate-signal", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["trading_signal"] == "SELL"
    assert data["composite_sentiment_index"] <= -0.25

def test_pydantic_validation_error():
    """
    Geçersiz/çok kısa bir haber metni gönderildiğinde 422 hatası döndüğünü doğrulayan test.
    """
    payload = {
        "headline": "Hi" # min_length=5 kuralını ihlal ediyor!
    }
    response = client.post("/analyze-headline", json=payload)
    assert response.status_code == 422