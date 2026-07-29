import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from explainability import CreditModelExplainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CreditRiskAPI")

app = FastAPI(
    title="Basel III/IV Uyumlu Kredi Risk Skorlama API'si",
    description="Müşterilerin Probability of Default (PD) değerini hesaplar, kredi skoru üretir ve karar gerekçelerini SHAP ile açıklar.",
    version="1.0.0"
)

# 1. API'ye gönderilecek verilerin yapısını (Pydantic şemasını) tanımlıyoruz
class ApplicantRequest(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Başvuranın yaşı", example=35)
    income: float = Field(..., ge=1000, description="Yıllık net gelir ($)", example=85000)
    emp_length: int = Field(..., ge=0, le=50, description="Mevcut iş yerindeki çalışma süresi (yıl)", example=5)
    loan_amount: float = Field(..., ge=500, description="Talep edilen kredi miktarı ($)", example=20000)
    debt_to_income: float = Field(..., ge=0.0, le=100.0, description="Borç / Gelir Oranı (%)", example=25.5)
    credit_history_length: int = Field(..., ge=0, description="Kredi geçmişinin uzunluğu (yıl)", example=10)
    historical_defaults: int = Field(..., ge=0, le=10, description="Geçmiş gecikmeli/ödenmemiş borç sayısı", example=0)
    loan_intent: str = Field(..., description="Kredi amacı (PERSONAL, EDUCATION, MEDICAL, VENTURE, HOMEIMPROVEMENT)", example="PERSONAL")

# 2. API çıktısının yapısını tanımlıyoruz
class PredictionResponse(BaseModel):
    probability_of_default: float = Field(..., description="Temerrüt Olasılığı (PD)")
    credit_score: int = Field(..., description="Kredi Skoru (300 - 850)")
    risk_rating: str = Field(..., description="Risk Derecesi (EXCELLENT, GOOD, FAIR, POOR)")
    decision: str = Field(..., description="Kredi Kararı (APPROVED, REJECTED)")
    shap_contributions: dict = Field(..., description="Karar gerekçeleri (SHAP değerleri)")

# 3. Model explainer nesnemizi başlatıyoruz (Uygulama ayağa kalkarken bir kez yüklenir)
try:
    explainer = CreditModelExplainer()
    logger.info("Model assets ve SHAP explainer başarıyla yüklendi.")
except Exception as e:
    logger.error(f"Model yüklenirken kritik hata: {e}")
    raise e

# PD Değerini standart Kredi Skoruna (300-850) çeviren finansal fonksiyon
def calculate_credit_score(pd: float) -> tuple:
    # Skorlama Formülü (PD arttıkça skor düşer)
    score = int(850 - (pd * 550))
    
    # Skor sınıfları
    if score >= 740:
        rating = "EXCELLENT"
        decision = "APPROVED"
    elif score >= 670:
        rating = "GOOD"
        decision = "APPROVED"
    elif score >= 580:
        rating = "FAIR"
        decision = "REJECTED" # Yüksek riskli sınıf, otomatik ret
    else:
        rating = "POOR"
        decision = "REJECTED"
        
    return score, rating, decision

@app.post("/predict", response_model=PredictionResponse)
def predict_credit_risk(request: ApplicantRequest):
    try:
        # Pydantic modelini normal Python sözlüğüne çevir
        applicant_data = request.model_dump()
        
        # SHAP ve Olasılık hesaplamasını çalıştır
        explanation = explainer.explain_instance(applicant_data)
        
        pd_val = explanation["probability_of_default"]
        shap_vals = explanation["contributions"]
        
        # Skor, Rating ve Karar hesapla
        score, rating, decision = calculate_credit_score(pd_val)
        
        return PredictionResponse(
            probability_of_default=round(pd_val, 4),
            credit_score=score,
            risk_rating=rating,
            decision=decision,
            shap_contributions=shap_vals
        )
    except Exception as e:
        logger.error(f"İstek işlenirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {"status": "healthy"}