# 📝 Proje 5 Kapsamlı Başucu Kitabı (Cheatsheet): Dolandırıcılık Tespiti (Fraud) & MLOps

Bu belge, Proje 5 kapsamında geliştirdiğimiz dengesiz veri işleme (SMOTE), XGBoost sınıflandırma, Isolation Forest anomali tespiti, MLflow deney takibi, optimum eşik arama (Optimal Thresholding), hibrit kural motoru ve FastAPI servis pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`transaction_dataset.py`** | `src/` | Hız/mesafe ve tutar oranları içeren 20.000 satırlık dengesiz veri üretir. | Gerçek bankacılık kart işlemlerini simüle eder. |
| **`fraud_preprocessor.py`** | `src/` | RobustScaler ve SMOTE ile veriyi işler. `transform_inference()` sunar. | Sadece Train setinde SMOTE yaparak ezberlemeyi önler; canlı tahmine imkan tanır. |
| **`model_trainer.py`** | `src/` | XGBoost ve Isolation Forest eğitir, PR-AUC ve F1 loglarını MLflow'a kaydeder. | Hibrit yapay zeka modelini eğitir ve optimum karar eşiğini (%28.23) bulur. |
| **`fraud_rule_engine.py`** | `src/` | Sert Kurallar + XGBoost + Isolation Forest çıktılarını birleştirir. | Milisaniyede `DECLINE`, `FLAG_FOR_REVIEW`, `APPROVE` kararlarını üretir. |
| **`app.py`** | `src/` | `/score-transaction` uç noktasını dış dünyaya sunan FastAPI web servisidir. | Modeli POS cihazı ve ödeme sistemleriyle konuşturan REST API köprüsüdür. |
| **`test_fraud_system.py`** | `tests/` | FastAPI TestClient ile tüm kararları ve Pydantic 422 hatalarını denetler. | Sistemin sıfır hata ile çalıştığını garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Fraud & MLOps Formülleri

### A. SMOTE (Synthetic Minority Over-sampling)
Azınlık sınıfı ($k$-NN) komşulukları arasında çizgi çekerek sentetik veriler türetir:

$$\mathbf{x}_{\text{yeni}} = \mathbf{x}_i + \lambda (\mathbf{x}_{\text{zi}} - \mathbf{x}_i), \quad \lambda \in [0, 1]$$

### B. Precision-Recall & F1-Score
* **Recall (Fraud Yakalama Oranı):** $\frac{TP}{TP + FN}$
* **Precision (Yanlış Alarm Oranı):** $\frac{TP}{TP + FP}$
* **F1-Score:** $2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. MLflow Run Başlatma ve Metrik Loglama
```python
import mlflow

mlflow.set_experiment("Financial_Fraud_Detection_Experiment")
with mlflow.start_run(run_name="XGBoost_Run"):
    mlflow.log_param("sampling_strategy", 0.3)
    mlflow.log_metric("pr_auc", pr_auc)
    mlflow.log_metric("recall", recall)
```

### B. PR-Curve İle Optimum Karar Eşiği Bulma
```python
from sklearn.metrics import precision_recall_curve
import numpy as np

precision_arr, recall_arr, thresholds = precision_recall_curve(y_test, y_pred_proba)
f1_scores = 2 * (precision_arr * recall_arr) / (precision_arr + recall_arr + 1e-8)
best_threshold = float(thresholds[np.argmax(f1_scores)])
```

### C. MLflow UI Sunucusunu Başlatma
```powershell
.venv\Scripts\mlflow.exe ui
```
*Erişim: `http://127.0.0.1:5000`*
