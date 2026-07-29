import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from customer_segmentation import CustomerSegmentationEngine
from survival_churn_model import SurvivalChurnModelEngine
from cltv_calculator import CLTVCalculator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CustomerAnalyticsAPI")

app = FastAPI(
    title="Müşteri Segmentasyonu, Churn & CLTV Analitiği API'si",
    description="Müşteri davranışlarını skorlar, K-Means segmentini belirler, Churn riskini ve 3 Yıllık CLTV değerini hesaplar.",
    version="1.0.0"
)

# --- Pydantic Şemaları ---

class CustomerAnalysisRequest(BaseModel):
    customer_id: str = Field(..., description="Müşteri ID", example="CUST_10025")
    age: int = Field(..., ge=18, le=100, description="Yaş", example=42)
    tenure_months: int = Field(..., ge=1, le=240, description="Bankadaki toplam süre (Ay)", example=36)
    balance: float = Field(..., ge=0.0, description="Mevcut bakiye ($)", example=85000.0)
    num_products: int = Field(..., ge=1, le=10, description="Ürün sayısı", example=2)
    has_credit_card: int = Field(..., ge=0, le=1, description="Kredi kartı var mı? (1/0)", example=1)
    is_active_member: int = Field(..., ge=0, le=1, description="Aktif üye mi? (1/0)", example=1)
    recency_days: float = Field(..., ge=1.0, description="Son işlemden bu yana geçen gün", example=15.0)
    frequency_year: int = Field(..., ge=1, description="Yıllık işlem sayısı", example=45)
    monetary_value: float = Field(..., ge=0.0, description="Yıllık işlem hacmi ($)", example=35000.0)

class CustomerAnalysisResponse(BaseModel):
    customer_id: str
    rfm_score: str
    estimated_monthly_margin: float
    cltv_36_months: float
    survival_timeline: dict
    retention_recommendation: str

# --- Nesnelerin Yüklenmesi ---

try:
    logger.info("Analitik ve CLTV hesaplayıcı nesneleri yükleniyor...")
    cltv_calc = CLTVCalculator()
    logger.info("Analitik Motor canlıya hazır.")
except Exception as e:
    logger.error(f"Nesneler yüklenirken hata: {e}")
    raise e

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Customer Segmentation & CLTV Engine"}

@app.post("/analyze-customer", response_model=CustomerAnalysisResponse)
def analyze_customer(request: CustomerAnalysisRequest):
    try:
        cust_dict = request.model_dump()
        cltv_res = cltv_calc.calculate_individual_cltv(cust_dict, months_ahead=36)
        
        # RFM Skoru Hesaplama (R: 1-5, F: 1-5, M: 1-5)
        rec = cust_dict['recency_days']
        freq = cust_dict['frequency_year']
        mon = cust_dict['monetary_value']
        
        r_score = 5 if rec <= 15 else (4 if rec <= 30 else (3 if rec <= 60 else (2 if rec <= 90 else 1)))
        f_score = 5 if freq >= 40 else (4 if freq >= 25 else (3 if freq >= 15 else (2 if freq >= 5 else 1)))
        m_score = 5 if mon >= 50000 else (4 if mon >= 25000 else (3 if mon >= 10000 else (2 if mon >= 2500 else 1)))
        
        rfm_str = f"{r_score}{f_score}{m_score}"

        # İkna ve Elde Tutma Önerisi
        cltv_val = cltv_res["cltv_36_months"]
        if cltv_val >= 5000:
            recommendation = "HIGH_PRIORITY: VIP Temsilci Ataması Yapılmalı & Özel İkna İndirimi Sunulmalı."
        elif cltv_val >= 1500:
            recommendation = "MEDIUM_PRIORITY: Otomatik Kampanya & Puan Hediyesi Bildirimi Gönderilmeli."
        else:
            recommendation = "LOW_PRIORITY: Standart E-posta İletişimi Sağlanmalı."

        return CustomerAnalysisResponse(
            customer_id=cltv_res["customer_id"],
            rfm_score=rfm_str,
            estimated_monthly_margin=cltv_res["estimated_monthly_margin"],
            cltv_36_months=cltv_res["cltv_36_months"],
            survival_timeline=cltv_res["survival_timeline"],
            retention_recommendation=recommendation
        )

    except Exception as e:
        logger.error(f"Müşteri analiz edilirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))