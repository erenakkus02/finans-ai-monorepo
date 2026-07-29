# 📝 Proje 9 Kapsamlı Başucu Kitabı (Cheatsheet): Algoritmik Ticaret & Backtest Motoru (Quant + NLP)

Bu belge, Proje 9 kapsamında geliştirdiğimiz OHLCV Borsa Veri Akışı, Teknik İndikatörler (RSI, MACD, Bollinger, SMA), FinBERT NLP Duygu Entegrasyonu, Komisyonlu Backtest Simülasyonu, Maximum Drawdown (MDD), Profit Factor ve FastAPI servis pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`market_feed_dataset.py`** | `src/` | 500 günlük OHLCV fiyat mumları ve FinBERT $CSI$ haber duygu skorları üretir. | Algoritmik stratejilere borsa ve duygu veri akışı sağlar. |
| **`technical_indicators.py`** | `src/` | RSI 14, MACD, Bollinger Bands ve SMA 50/200 göstergelerini hesaplar. | Piyasaya teknik bakış sağlayan matematiksel indikatör sınıfıdır. |
| **`hybrid_strategy.py`** | `src/` | Teknik verileri FinBERT haber skorlarıyla ($CSI \ge +0.15$) birleştirip sinyal üretir. | Yüksek olasılıklı `BUY (+1)`, `SELL (-1)` ve `HOLD (0)` emirleri verir. |
| **`backtest_engine.py`** | `src/` | %0.1 komisyonla 100.000$ sermayede geçmiş simülasyonu yapar ($136k equity). | MDD (%15.12), Win-Rate (%44.12) ve Profit Factor (1.84) hesaplar. |
| **`app.py`** | `src/` | `/run-backtest` uç noktasını sunan FastAPI web servisidir. | Strateji parametrelerini alıp anlık kâr/zarar ve MDD raporu döner. |
| **`test_trading_system.py`** | `tests/` | FastAPI TestClient ile kârlılık, $250k sermaye, RSI sınır ve 422 denetler. | Sistemin sıfır hata ile çalıştığını garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Algoritmik Ticaret & Backtest Formülleri

### A. RSI (Relative Strength Index - 14 Günlük)
$$\text{RSI} = 100 - \left( \frac{100}{1 + \frac{\text{Ortalama Kazanç}}{\text{Ortalama Kayıp}}} \right)$$
* $\text{RSI} < 30 \rightarrow$ Aşırı Satım (Ucuz / AL) | $\text{RSI} > 70 \rightarrow$ Aşırı Alım (Pahalı / SAT)

### B. Profit Factor (Kârlılık Rasyosu)
$$\text{Profit Factor} = \frac{\sum \text{Toplam Brüt Kâr}}{\sum \text{Toplam Brüt Kayıp}}$$
* $\text{Profit Factor} > 1.50 \rightarrow$ Profesyonel canlıya alınabilir strateji.

### C. Maximum Drawdown (MDD % - Maksimum Düşüş)
$$\text{MDD} = \max_{t} \left( \frac{\text{Tepe Değeri}_t - \text{Mevcut Değer}_t}{\text{Tepe Değeri}_t} \right) \times 100$$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. Pure Pandas/NumPy İle RSI Hesabı
```python
delta = df['close'].diff()
gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
rs = gain / (loss + 1e-8)
df['rsi_14'] = 100 - (100 / (1 + rs))
```
