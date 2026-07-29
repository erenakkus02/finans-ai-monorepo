# 📝 Proje 4 Kapsamlı Başucu Kitabı (Cheatsheet): Finansal Duygu Analizi & FinBERT

Bu belge, Proje 4 kapsamında geliştirdiğimiz Transformer (BERT) tabanlı doğal dil işleme (NLP), FinBERT duygu analizi, Bileşik Duygu Endeksi (CSI) hesaplama, sinyal motoru ve FastAPI dağıtım pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`dataset_loader.py`** | `src/` | Finansal haber başlıklarını oluşturan ve yükleyen modüldür. | Modelin doğruluğunu ölçeceğimiz kıyaslama (benchmark) kümesini yönetir. |
| **`finbert_classifier.py`** | `src/` | Hugging Face `ProsusAI/finbert` modelini yükleyip duygu olasılıklarını hesaplar. | Metinleri anlayıp 3 sınıfa (`positive`, `negative`, `neutral`) ayıran yapay zeka beynidir. |
| **`signal_generator.py`** | `src/` | Şirket bazlı haberleri toplar, CSI skoru hesaplar ve `BUY/SELL/HOLD` sinyali üretir. | NLP çıktılarını finansal alım-satım kararlarına dönüştüren sinyal motorudur. |
| **`app.py`** | `src/` | `/analyze-headline` ve `/generate-signal` uçlarını dış dünyaya açan web servisidir. | Yapay zeka modelini canlı algoritmik borsa botlarına bağlayan REST API köprüsüdür. |
| **`test_sentiment_pipeline.py`** | `tests/` | FastAPI TestClient ile tüm uçları ve sinyal eşiklerini denetleyen birim test suitidir. | Sistemin sıfır hata ile çalıştığını garanti eder. |

---

## ⚙️ 2. Temel NLP & Transformer Formülleri

### A. Softmax Olasılık Fonksiyonu
Modelin ham çıktısı olan Logit sayılarını 0 ile 1 arasında olasılıklara dönüştürür:

$$\text{Softmax}(z_i) = \frac{e^{z_i}}{\sum_{j} e^{z_j}}$$

### B. Bileşik Duygu Endeksi (Composite Sentiment Index - CSI)
Bir hisse hakkındaki tüm haberlerin ortalama duygu yönünü $-1.0$ ile $+1.0$ arasında hesaplar:

$$\text{CSI} = \frac{\sum (\text{Prob}_{\text{Positive}} - \text{Prob}_{\text{Negative}})}{N}$$

* $\text{CSI} \ge +0.25 \rightarrow \mathbf{BUY}$
* $\text{CSI} \le -0.25 \rightarrow \mathbf{SELL}$
* $-0.25 < \text{CSI} < +0.25 \rightarrow \mathbf{HOLD}$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. Hugging Face Model & Tokenizer Yükleme
```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification

tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
model.eval()
```

### B. PyTorch ile Tahmin Yapma (`torch.no_grad()`)
```python
import torch
import torch.nn.functional as F

inputs = tokenizer("Apple revenue surges", return_tensors="pt", padding=True, truncation=True)

with torch.no_grad():
    outputs = model(**inputs)
    probs = F.softmax(outputs.logits, dim=1).squeeze().tolist()
```

### C. FastAPI `--app-dir src` Çalıştırma
```powershell
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
