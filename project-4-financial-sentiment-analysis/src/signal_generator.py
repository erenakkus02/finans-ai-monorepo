from finbert_classifier import FinBERTClassifier
from dataset_loader import FinancialDatasetLoader

class FinancialSignalGenerator:
    """
    FinBERT duygu analizi çıktılarını alır, belirli bir şirket (Ticker) için
    Bileşik Duygu Endeksi (CSI) hesaplar ve BUY/SELL/HOLD sinyali üretir.
    """
    def __init__(self, classifier: FinBERTClassifier = None):
        if classifier is None:
            self.classifier = FinBERTClassifier()
        else:
            self.classifier = classifier

    def generate_signal_for_ticker(self, ticker: str, headlines: list) -> dict:
        """
        Bir hisseye ait tüm haber başlıklarını analiz eder ve toplu yatırım sinyali üretir.
        """
        if not headlines:
            return {
                "ticker": ticker.upper(),
                "error": "Bu hisse için haber bulunamadı."
            }

        # 1. Tüm haberleri FinBERT ile analiz et
        predictions = self.classifier.predict_batch(headlines)

        # 2. Bileşik Duygu Endeksi (CSI) Hesaplama
        total_pos = 0.0
        total_neg = 0.0

        for pred in predictions:
            probs = pred["probabilities"]
            total_pos += probs["positive"]
            total_neg += probs["negative"]

        n_headlines = len(predictions)
        
        # CSI Formülü: (Toplam Pozitif - Toplam Negatif) / Haber Sayısı
        csi_score = (total_pos - total_neg) / n_headlines

        # 3. Sinyal Karar Mekanizması
        if csi_score >= 0.25:
            signal = "BUY"
            sentiment_summary = "BULLISH (Yükseliş Eğilimi)"
        elif csi_score <= -0.25:
            signal = "SELL"
            sentiment_summary = "BEARISH (Düşüş Eğilimi)"
        else:
            signal = "HOLD"
            sentiment_summary = "NEUTRAL (Yatay / Kararsız)"

        return {
            "ticker": ticker.upper(),
            "analyzed_headlines_count": n_headlines,
            "composite_sentiment_index": round(csi_score, 4),
            "sentiment_summary": sentiment_summary,
            "trading_signal": signal,
            "detailed_predictions": predictions
        }

if __name__ == "__main__":
    # Test Edelim!
    loader = FinancialDatasetLoader()
    generator = FinancialSignalGenerator()

    # Apple (AAPL) haberlerini çekelim ve sinyal üretelim
    aapl_headlines = loader.get_headlines_by_ticker("AAPL")
    aapl_signal = generator.generate_signal_for_ticker("AAPL", aapl_headlines)

    print("\n================ APPLE (AAPL) YATIRIM SİNYALİ ================")
    print(f"İncelenen Haber Sayısı : {aapl_signal['analyzed_headlines_count']}")
    print(f"Bileşik Duygu Skoru (CSI): {aapl_signal['composite_sentiment_index']}")
    print(f"Piyasa Algısı (Summary)  : {aapl_signal['sentiment_summary']}")
    print(f"ÜRETİLEN YATIRIM SİNYALİ : *** {aapl_signal['trading_signal']} ***")

    # Tesla (TSLA) haberlerini çekelim ve sinyal üretelim
    tsla_headlines = loader.get_headlines_by_ticker("TSLA")
    tsla_signal = generator.generate_signal_for_ticker("TSLA", tsla_headlines)

    print("\n================ TESLA (TSLA) YATIRIM SİNYALİ ================")
    print(f"İncelenen Haber Sayısı : {tsla_signal['analyzed_headlines_count']}")
    print(f"Bileşik Duygu Skoru (CSI): {tsla_signal['composite_sentiment_index']}")
    print(f"Piyasa Algısı (Summary)  : {tsla_signal['sentiment_summary']}")
    print(f"ÜRETİLEN YATIRIM SİNYALİ : *** {tsla_signal['trading_signal']} ***")