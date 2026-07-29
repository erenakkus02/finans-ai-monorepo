# 📝 Proje 7 Kapsamlı Başucu Kitabı (Cheatsheet): Zaman Serisi Fiyat & Volatilite Tahmini (PyTorch LSTM)

Bu belge, Proje 7 kapsamında geliştirdiğimiz Zaman Serileri Analizi, ADF Durağanlık Testi, PyTorch LSTM Derin Öğrenme Mimarisi, ARIMA Benchmarking, Volatilite Risk Motoru ve FastAPI servis pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`market_timeseries_dataset.py`** | `src/` | 1.250 günlük (~5 yıl) borsa fiyat ve volatilite verisi simüle eder. | Zaman serisini kronolojik olarak (%80 Train, %20 Test) böler. |
| **`timeseries_preprocessor.py`** | `src/` | ADF testi yapar, MinMaxScaler uygular ve 30 günlük 3D Tensor dizileri üretir. | Ham fiyatın durağan olmadığını ($p=0.95$), log getirinin durağan olduğunu ($p=0.00$) kanıtlar. |
| **`lstm_forecaster.py`** | `src/` | 2-katmanlı PyTorch LSTM ve ARIMA(1,1,1) modellerini eğitir ve karşılaştırır. | PyTorch LSTM modelini eğiterek ARIMA'ya kıyasla 2 kat daha düşük RMSE ($12.82 vs $26.53) elde eder. |
| **`volatility_engine.py`** | `src/` | 20 günlük hareketli yıllıklandırılmış oynaklığı ($\sigma \times \sqrt{252}$) hesaplar. | Piyasa risk rejimlerini (`LOW_RISK`, `MEDIUM_RISK`, `HIGH_RISK`) sınıflandırır. |
| **`app.py`** | `src/` | `/forecast-price` uç noktasını sunan FastAPI web servisidir. | 30 günlük fiyat dizisini alıp 31. günün hedeflenen Dolar fiyatını ve trend sinyalini döner. |
| **`test_timeseries_system.py`** | `tests/` | FastAPI TestClient ile tüm tahminleri, volatilite hesaplarını ve 422 denetler. | Sistemin sıfır hata ile çalıştığını garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Zaman Serileri & PyTorch Formülleri

### A. Augmented Dickey-Fuller (ADF) Durağanlık Hipotezi
* **$H_0$ (Null Hypothesis):** Veri DURAĞAN DEĞİLDİR (Birim Kök / Unit Root İçerir).
* **$H_1$ (Alternative):** Veri DURAĞANDIR.
* **Karar Kuralı:** $p\text{-value} < 0.05 \rightarrow H_0 \text{ Reddedilir (Veri Durağandır!)}$

### B. Yıllıklandırılmış Oynaklık (Annualized Volatility)
$$\sigma_{\text{yıllık}} = \sigma_{\text{günlük}} \times \sqrt{252}$$

### C. Logaritmik Günlük Getiri (Log Returns)
$$r_t = \ln \left( \frac{P_t}{P_{t-1}} \right)$$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. PyTorch LSTM Model Tanımı
```python
import torch.nn as nn

class LSTMForecasterNet(nn.Module):
    def __init__(self, input_size=1, hidden_size=64, num_layers=2):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=0.2)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])
```

### B. PyTorch 3D Tensor Şekillendirme
```python
# Shape: (Batch Size, Sequence Length = 30, Input Features = 1)
X_tensor = torch.tensor(X_numpy, dtype=torch.float32)
```
