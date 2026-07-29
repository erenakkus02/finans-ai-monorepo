# 📝 Proje 6 Kapsamlı Başucu Kitabı (Cheatsheet): Müşteri Segmentasyonu, Churn & Sağkalım Analizi

Bu belge, Proje 6 kapsamında geliştirdiğimiz RFM Analizi, K-Means Kümeleme, Sağkalım Analizi (Kaplan-Meier & Cox Proportional Hazards), CatBoost Churn Tahmini, Müşteri Yaşam Boyu Değeri (CLTV) ve FastAPI servis pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`banking_customer_dataset.py`** | `src/` | 10.000 müşterilik davranışsal ve zaman boyutlu (Time-to-Event) veri üretir. | Terk ve Sağkalım Analizi modellerine veri sağlar. |
| **`customer_segmentation.py`** | `src/` | RFM skorları hesaplar ve K-Means ($k=4$) ile müşterileri kümeleyip etiketler. | `AT_RISK` (%38.66 terk) ile `LOYAL` (%24.68 terk) segmentlerini izole eder. |
| **`survival_churn_model.py`** | `src/` | Kaplan-Meier $S(t)$, CoxPH Tehlike Oranları ($e^{\beta}$) ve CatBoost Churn eğitir. | Müşterinin ne zaman terk edeceğini ve risk katsayılarını ($e^{\beta}$) bulur. |
| **`cltv_calculator.py`** | `src/` | Kâr marjı, $S(t)$ ve %10 iskonto oranıyla bireysel 3 Yıllık CLTV hesaplar. | Müşterinin net bugünkü değerini ($8,528.70 vs $495.21) belirler. |
| **`app.py`** | `src/` | `/analyze-customer` uç noktasını sunan FastAPI web servisidir. | Müşteri verilerini alıp VIP ikna ve pazarlama aksiyon önerileri üretir. |
| **`test_customer_analytics.py`** | `tests/` | FastAPI TestClient ile VIP routing, sağkalım monotonluğu ve 422 denetler. | Sistemin sıfır hata ile çalıştığını garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Sağkalım & CLTV Formülleri

### A. Kaplan-Meier Sağkalım Fonksiyonu
Belirli bir $t$ anında müşterinin bankada kalma (sağkalım) olasılığı:

$$\hat{S}(t) = \prod_{t_i \le t} \left( 1 - \frac{d_i}{n_i} \right)$$

### B. Cox Proportional Hazards Model (Tehlike Oranı)
Müşteri özelliklerinin terk tehlikesine etkisi:

$$h(t | \mathbf{x}) = h_0(t) \exp(\boldsymbol{\beta}^T \mathbf{x}), \quad \text{Hazard Ratio} = \exp(\beta_i)$$

* **$\text{HR} < 1.0$:** Koruyucu Faktör (Örn: `num_products` $\text{HR} = 0.7221 \rightarrow \%27.79$ risk düşüşü).
* **$\text{HR} > 1.0$:** Tehlikeli Faktör.

### C. Sağkalım Destekli CLTV Formülü
$$\text{CLTV} = \sum_{t=1}^{T} \frac{\text{Aylık Marj}_t \times \hat{S}(t)}{\left(1 + \frac{r}{12}\right)^t}$$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. Lifelines İle Kaplan-Meier Eğrisi Çizme
```python
from lifelines import KaplanMeierFitter

kmf = KaplanMeierFitter()
kmf.fit(durations=df['duration_months'], event_observed=df['churn'])
prob_12m = kmf.predict(12) # 12. Ayda kalma olasılığı
```

### B. Lifelines İle CoxPH Tehlike Oranları Analizi
```python
from lifelines import CoxPHFitter

cph = CoxPHFitter()
cph.fit(df, duration_col='duration_months', event_col='churn')
hazard_ratios = cph.summary[['exp(coef)', 'p']]
```
