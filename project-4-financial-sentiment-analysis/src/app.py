import logging
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from finbert_classifier import FinBERTClassifier
from signal_generator import FinancialSignalGenerator
from dataset_loader import FinancialDatasetLoader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FinancialSentimentAPI")

app = FastAPI(
    title="FinBERT Finansal Piyasa Duygu Analizi & Sinyal API'si",
    description="Haber başlıklarını FinBERT ile analiz eder, Bileşik Duygu Endeksi (CSI) hesaplar ve BUY/SELL/HOLD sinyalleri üretir.",
    version="1.0.0"
)

# --- Pydantic Şemaları (Girdi / Çıktı Doğrulama) ---

class HeadlineAnalysisRequest(BaseModel):
    headline: str = Field(..., min_length=5, description="Analiz edilecek finansal haber başlığı", example="Apple reports record quarterly revenue growth.")

class TickerSignalRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10, description="Hisse simgesi (Örn: AAPL, NVDA, TSLA)", example="AAPL")
    custom_headlines: Optional[List[str]] = Field(default=None, description="Opsiyonel: Manuel haber başlıkları listesi")

# --- Model ve Sinyal Nesnelerinin Yüklenmesi ---

try:
    logger.info("FinBERT ve Signal Generator nesneleri yükleniyor...")
    classifier = FinBERTClassifier()
    signal_generator = FinancialSignalGenerator(classifier=classifier)
    dataset_loader = FinancialDatasetLoader()
    logger.info("Tüm yapay zeka nesneleri başarıyla hazırlandı.")
except Exception as e:
    logger.error(f"Yapay zeka modelleri yüklenirken hata: {e}")
    raise e

# --- REST API Uç Noktaları (Endpoints) ---

@app.get("/health")
def health_check():
    """API ve model sağlık kontrolü."""
    return {"status": "healthy", "model": "ProsusAI/finbert"}

@app.post("/analyze-headline")
def analyze_single_headline(request: HeadlineAnalysisRequest):
    """
    Tek bir haber başlığının FinBERT duygu olasılıklarını ve güven skorunu döndürür.
    """
    try:
        result = classifier.predict_headline(request.headline)
        return result
    except Exception as e:
        logger.error(f"Başlık analiz edilirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-signal")
def generate_ticker_signal(request: TickerSignalRequest):
    """
    Bir hisse simgesi için haberleri toplar, Bileşik Duygu Endeksi (CSI) hesaplar
    ve BUY/SELL/HOLD sinyali üretir.
    """
    try:
        ticker = request.ticker.upper()
        
        # Eğer kullanıcı kendi haberlerini göndermişse onları kullan, 
        # göndermemişse sistemdeki veri setinden haberleri çek
        if request.custom_headlines and len(request.custom_headlines) > 0:
            headlines = request.custom_headlines
        else:
            headlines = dataset_loader.get_headlines_by_ticker(ticker)

        if not headlines:
            raise HTTPException(
                status_code=404, 
                detail=f"'{ticker}' simgesi için sistemde haber bulunamadı. Lütfen 'custom_headlines' parametresi ile haber gönderin."
            )

        signal_result = signal_generator.generate_signal_for_ticker(ticker, headlines)
        return signal_result

    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        logger.error(f"Sinyal üretilirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))