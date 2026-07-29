# 📝 Proje 3 Kapsamlı Başucu Kitabı (Cheatsheet): Kredi Risk Skorlama ve PD Modelleme

Bu belge, Proje 3 kapsamında geliştirdiğimiz kredi risk skorlama (PD), Weight of Evidence (WoE) dönüştürme, LightGBM modelleme, SHAP açıklanabilirlik analizi ve FastAPI serving pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`credit_dataset.py`** | `src/` | 10.000 satırlık sentetik finansal veri üreten ve Train/Test olarak bölen modüldür. | Tamamen tekrarlanabilir, dış bağımlılıksız test yapmamızı sağlar. |
| **`woe_transformer.py`** | `src/` | Sürekli ve kategorik özellikleri WoE gruplarına bölüp IV değerlerini hesaplayan modüldür. | Modeli Basel regülasyonlarına uygun doğrusal risk ağırlıklarına taşır. |
| **`model_trainer.py`** | `src/` | Optuna ile parametre arayan, LightGBM eğiten ve model nesnelerini paketleyip kaydeden modüldür. | Risk puanlarını tahmin eden final yapay zeka modelidir. |
| **`explainability.py`** | `src/` | `shap` kütüphanesini kullanarak kredi kararlarının gerekçelerini hesaplayan modüldür. | Kredi reddi durumunda müşteriye ve denetleyicilere yasal gerekçe sunar. |
| **`app.py`** | `src/` | Model tahminlerini ve SHAP açıklamalarını `/predict` ucuyla sunan FastAPI web servisidir. | Modeli canlı bankacılık sistemlerine entegre edecek REST API köprüsüdür. |
| **`test_risk_model.py`** | `tests/` | FastAPI TestClient ile API uçlarını, karar mantıklarını ve veri doğrulamayı test eder. | CI/CD süreçlerinde kod kalitesini garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Risk Modelleme Formülleri

### A. Weight of Evidence (WoE - Kanıt Ağırlığı)
Bir gruptaki iyi ödeyenlerin (Good) oranının, batanların (Bad) oranına bölümünün doğal logaritmasıdır:

$$\text{WoE}_i = \ln \left( \frac{\text{Good}_i / \text{Good}_{\text{Toplam}}}{\text{Bad}_i / \text{Bad}_{\text{Toplam}}} \right)$$

* **Yorum:** Değer pozitif ise düşük risk, negatif ise yüksek risk anlamına gelir.

### B. Information Value (IV - Bilgi Değeri)
Bir özelliğin tahmin gücünü ölçen metriktir:

$$\text{IV} = \sum_{i=1}^{k} \left( \frac{\text{Good}_i}{\text{Good}_{\text{Toplam}}} - \frac{\text{Bad}_i}{\text{Bad}_{\text{Toplam}}} \right) \times \text{WoE}_i$$

* **Yorum:** $IV < 0.02$ ise değersizdir. $IV \in [0.30 - 0.50]$ arası en güçlü, $IV > 0.50$ ise aşırı güçlü (riskli) özelliktir.

### C. Gini Katsayısı
Modelin müşterileri risk sınıflandırma başarısını gösteren bankacılık standardı metriktir:

$$\text{Gini} = 2 \times \text{ROC-AUC} - 1$$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. Uvicorn `--app-dir` Kullanımı
`src` klasörü altındaki FastAPI uygulamasını başlatırken oluşan `ModuleNotFoundError` hatasını önlemek için:
```powershell
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```

### B. PD Olasılığından Kredi Skoru (300-850) Hesaplama
```python
def calculate_credit_score(pd: float) -> int:
    score = int(850 - (pd * 550))
    return score
```

### C. FastAPI TestClient ile HTTP Testi
```python
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

### D. Pydantic ile Veri Doğrulama (FastAPI Request Validation)
Kredi çekecek kişilerin yaş aralığının 18-100 arasında olmasını garanti eden alan tanımı:
```python
from pydantic import BaseModel, Field

class ApplicantRequest(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Yaş sınırı")
```
