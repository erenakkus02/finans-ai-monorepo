import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from fraud_rule_engine import FraudRuleEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FraudDetectionAPI")

app = FastAPI(
    title="Hibrit Finansal Dolandırıcılık Tespiti (Fraud Detection) API'si",
    description="Sert İş Kuralları, XGBoost ML Olasılıkları ve Isolation Forest Anomali Skoru ile kart harcamalarını anlık skorlar.",
    version="1.0.0"
)

# --- Pydantic İstek ve Yanıt Şemaları ---

class TransactionRequest(BaseModel):
    tx_amount: float = Field(..., gt=0.0, description="Harcama Tutarı ($)", example=1500.0)
    avg_amount_30d: float = Field(..., gt=0.0, description="Son 30 gündeki ortalama harcama ($)", example=50.0)
    amount_ratio: float = Field(..., gt=0.0, description="Harcamanın ortalamaya oranı", example=30.0)
    tx_during_last_hour: int = Field(..., ge=0, description="Son 1 saatteki işlem sayısı", example=4)
    distance_from_home_km: float = Field(..., ge=0.0, description="Evden uzaklık (km)", example=800.0)
    time_since_last_tx_min: float = Field(..., gt=0.0, description="Bir önceki işlemden bu yana geçen süre (dk)", example=5.0)
    speed_kmh: float = Field(..., ge=0.0, description="Hesaplanan işlem hızı (km/h)", example=9600.0)
    tx_hour: int = Field(..., ge=0, le=23, description="İşlem saati (0-23)", example=3)
    is_international: int = Field(..., ge=0, le=1, description="Uluslararası işlem mi? (1: Evet, 0: Hayır)", example=1)

class TransactionResponse(BaseModel):
    verdict: str = Field(..., description="Nihai Karar (APPROVE, FLAG_FOR_REVIEW, DECLINE)")
    risk_level: str = Field(..., description="Risk Seviyesi (LOW, MEDIUM, HIGH, EXTREME)")
    fraud_probability: float = Field(..., description="Yapay Zeka Fraud Olasılığı")
    is_anomaly: bool = Field(..., description="Isolation Forest Anomali mi?")
    optimal_threshold_used: float = Field(..., description="Kullanılan Karar Eşiği")
    reason: str = Field(..., description="Karar Gerekçesi / Açıklama")

# --- Rule Engine ve Model Yükleme ---

try:
    logger.info("Hibrit Fraud Kural Motoru yükleniyor...")
    engine = FraudRuleEngine()
    logger.info("Fraud Motoru canlıya hazır.")
except Exception as e:
    logger.error(f"Fraud Motoru yüklenirken hata: {e}")
    raise e

# --- REST API Uç Noktaları ---

@app.get("/health")
def health_check():
    """API ve model sağlık kontrolü."""
    return {"status": "healthy", "engine": "XGBoost + IsolationForest + HardRules"}

@app.post("/score-transaction", response_model=TransactionResponse)
def score_transaction(request: TransactionRequest):
    """
    Gelen kart harcamasını gerçek zamanlı skorlar ve anlık karar döner.
    """
    try:
        raw_tx = request.model_dump()
        result = engine.evaluate_transaction(raw_tx)
        return TransactionResponse(**result)
    except Exception as e:
        logger.error(f"İşlem skorlanırken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))