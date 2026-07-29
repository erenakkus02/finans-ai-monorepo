# pyrefly: ignore [missing-import]
import torch
# pyrefly: ignore [missing-import]
import torch.nn.functional as F
# pyrefly: ignore [missing-import]
from transformers import AutoTokenizer, AutoModelForSequenceClassification

class FinBERTClassifier:
    """
    ProsusAI/finbert Transformer modelini kullanarak finansal metinlerin 
    duygu analizini (Positive, Negative, Neutral) yapan sınıf.
    """
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        self.model_name = model_name
        print(f"FinBERT modeli yükleniyor ({self.model_name})... Lütfen bekleyin.")
        
        # 1. Tokenizer ve Pre-trained Modeli Hugging Face'ten yüklüyoruz
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
        
        # Modeli değerlendirme (inference) moduna alıyoruz
        self.model.eval()
        
        # Modelin etiket haritası (0: positive, 1: negative, 2: neutral)
        self.labels = ["positive", "negative", "neutral"]
        print("FinBERT modeli başarıyla yüklendi ve hazır!")

    def predict_headline(self, headline: str) -> dict:
        """
        Tek bir haber başlığı için duygu olasılıklarını ve en yüksek etiketi hesaplar.
        """
        # 1. Metni Tokenize Et (Sayısal Tensor'e Dönüştür)
        inputs = self.tokenizer(
            headline,
            return_tensors="pt", # PyTorch Tensor formatı
            padding=True,
            truncation=True,
            max_length=512
        )

        # 2. PyTorch ile Tahmin Yap (Gradyan takibini kapatıyoruz)
        with torch.no_grad():
            outputs = self.model(**inputs)
            
            # Ham çıktılar (Logits)
            logits = outputs.logits
            
            # Softmax ile Logit'leri 0-1 arası olasılıklara dönüştür
            probabilities = F.softmax(logits, dim=1).squeeze().tolist()

        # 3. Sonuçları etiket isimleriyle eşleştir
        prob_dict = {
            self.labels[i]: round(probabilities[i], 4)
            for i in range(len(self.labels))
        }

        # En yüksek olasılığa sahip etiket ve güven skoru
        top_label = max(prob_dict, key=prob_dict.get)
        confidence_score = prob_dict[top_label]

        return {
            "headline": headline,
            "predicted_sentiment": top_label,
            "confidence_score": confidence_score,
            "probabilities": prob_dict
        }

    def predict_batch(self, headlines: list) -> list:
        """
        Birden fazla haber başlığını toplu (batch) olarak analiz eder.
        """
        results = []
        for headline in headlines:
            results.append(self.predict_headline(headline))
        return results

if __name__ == "__main__":
    # Test Edelim!
    classifier = FinBERTClassifier()
    
    sample_headline = "Nvidia quarterly profits surge by 40 percent following strong AI chip demand."
    result = classifier.predict_headline(sample_headline)
    
    print("\n--- TAHMİN SONUCU ---")
    print(f"Haber: {result['headline']}")
    print(f"Tahmin Edilen Duygu: {result['predicted_sentiment'].upper()}")
    print(f"Güven Skoru: %{result['confidence_score'] * 100:.2f}")
    print(f"Tüm Olasılıklar: {result['probabilities']}")