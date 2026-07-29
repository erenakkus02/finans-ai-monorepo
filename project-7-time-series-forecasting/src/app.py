import os
import joblib
# pyrefly: ignore [missing-import]
import torch
import logging
import numpy as np
import pandas as pd
from typing import List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from lstm_forecaster import LSTMForecasterNet
from volatility_engine import VolatilityEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TimeSeriesAPI")

app = FastAPI(
    title="Finansal Zaman Serileri Fiyat & Oynaklık Tahmin API'si",
    description="PyTorch LSTM Derin Öğrenme modeli ile geçmiş 30 günün fiyat dizisinden gelecek fiyatı ve volatilite risk rejimini tahmin eder.",
    version="1.0.0"
)

# --- Pydantic İstek ve Yanıt Şemaları ---

class ForecastRequest(BaseModel):
    historical_30_days_prices: List[float] = Field(
        ..., 
        min_length=30, 
        max_length=30, 
        description="Geçmiş 30 günün borsa kapanış fiyatları ($)",
        example=[
            100.0, 101.2, 100.8, 102.5, 103.1, 102.9, 104.0, 105.2, 104.8, 106.1,
            105.9, 107.0, 108.3, 107.9, 109.1, 110.2, 109.8, 111.0, 112.4, 111.9,
            113.1, 114.2, 113.8, 115.0, 116.3, 115.9, 117.1, 118.2, 117.8, 119.0
        ]
    )

class ForecastResponse(BaseModel):
    current_last_price: float = Field(..., description="Son günün fiyatı ($)")
    predicted_next_price: float = Field(..., description="PyTorch LSTM Tahmini (Gelecek Gün) ($)")
    expected_return_pct: float = Field(..., description="Beklenen getiri yüzdesi (%)")
    trend_signal: str = Field(..., description="Yönsel Trend Sinyali (BULLISH_UPTREND / BEARISH_DOWNTREND)")
    annualized_volatility_pct: float = Field(..., description="Yıllıklandırılmış Oynaklık (%)")
    risk_regime: str = Field(..., description="Piyasa Risk Rejimi (LOW_RISK, MEDIUM_RISK, HIGH_RISK)")

# --- Modellerin Yüklenmesi ---

try:
    logger.info("PyTorch LSTM modeli ve varlıkları yükleniyor...")
    assets = joblib.load("models/timeseries_assets.joblib")
    scaler = assets["scaler"]
    
    lstm_model = LSTMForecasterNet()
    lstm_model.load_state_dict(torch.load("models/lstm_model.pth"))
    lstm_model.eval()
    
    vol_engine = VolatilityEngine()
    logger.info("Zaman Serisi Motoru canlıya hazır.")
except Exception as e:
    logger.error(f"Modeller yüklenirken hata: {e}")
    raise e

@app.get("/health")
def health_check():
    return {"status": "healthy", "engine": "PyTorch LSTM + VolatilityEngine"}

@app.post("/forecast-price", response_model=ForecastResponse)
def forecast_price(request: ForecastRequest):
    try:
        prices = np.array(request.historical_30_days_prices).reshape(-1, 1)
        last_price = float(prices[-1, 0])

        # 1. MinMaxScaler ile ölçekleyelim
        scaled_prices = scaler.transform(prices)
        
        # 2. PyTorch 3D Tensor Dönüşümü: (1, 30, 1)
        input_tensor = torch.tensor(scaled_prices, dtype=torch.float32).unsqueeze(0)

        # 3. PyTorch LSTM Canlı İleri Yayılım (Forward Pass)
        with torch.no_grad():
            pred_scaled = lstm_model(input_tensor).numpy()

        # 4. Gerçek Dolar fiyatına geri dönüştürme (Inverse Transform)
        predicted_price = float(scaler.inverse_transform(pred_scaled)[0, 0])
        
        # Beklenen Getiri ve Trend Yönü
        expected_return_pct = float(((predicted_price - last_price) / last_price) * 100.0)
        trend_signal = "BULLISH_UPTREND" if expected_return_pct >= 0 else "BEARISH_DOWNTREND"

        # Volatilite Hesabı (Log getirilerden)
        log_returns = pd.Series(np.diff(np.log(prices.flatten())))
        annual_vol = vol_engine.calculate_annualized_volatility(log_returns)
        risk_info = vol_engine.classify_risk_regime(annual_vol)

        return ForecastResponse(
            current_last_price=round(last_price, 2),
            predicted_next_price=round(predicted_price, 2),
            expected_return_pct=round(expected_return_pct, 2),
            trend_signal=trend_signal,
            annualized_volatility_pct=risk_info["annualized_volatility_pct"],
            risk_regime=risk_info["risk_regime"]
        )

    except Exception as e:
        logger.error(f"Zaman serisi tahmin edilirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))