# 📝 Proje 8 Kapsamlı Başucu Kitabı (Cheatsheet): Portföy Optimizasyonu & Risk Yönetimi (Markowitz & VaR)

Bu belge, Proje 8 kapsamında geliştirdiğimiz Modern Portföy Teorisi (MPT), Kovaryans Matrisi Analytics, `scipy.optimize` Sharpe Oranı Optimizasyonu, Monte Carlo Simülasyonu, Value at Risk (VaR & CVaR) ve FastAPI servis pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`multi_asset_dataset.py`** | `src/` | 5 teknoloji hissesinin (`AAPL`, `NVDA`, `MSFT`, `AMZN`, `GOOGL`) korelasyonlu fiyat verisini üretir. | Çoklu varlık sepeti simülasyonu sağlar. |
| **`portfolio_preprocessor.py`** | `src/` | Log getiriler, Yıllıklandırılmış Getiri Vektörü ($\boldsymbol{\mu}$) ve Kovaryans Matrisi ($\boldsymbol{\Sigma}$) hesaplar. | Optimizasyonun ihtiyaç duyduğu matris matematiğini hazırlar. |
| **`markowitz_optimizer.py`** | `src/` | `scipy.optimize` (SLSQP) ile Max Sharpe (%79.88 AAPL, %20.12 NVDA) ve Min Volatility bulur. `models/portfolio_model_assets.joblib` kaydeder. | İdeal hisse dağılımlarını hesaplar ve modelleri serileştirir. |
| **`var_risk_engine.py`** | `src/` | 1 Milyon Dolar için %95 ve %99 Güvenle 1 Günlük VaR ($23.566,36) ve CVaR ($30.442,78) hesaplar. | Kriz anındaki olası maksimum zararları Dolar bazında ölçer. |
| **`app.py`** | `src/` | `/optimize-portfolio` uç noktasını sunan FastAPI web servisidir. | Ana sermayeyi alıp Dolar bazında hisse dağılımı ve VaR risk raporu döner. |
| **`test_portfolio_system.py`** | `tests/` | FastAPI TestClient ile ağırlık toplamı %100, Dolar korunumu ve VaR sınırlarını denetler. | Sistemin sıfır hata ile çalıştığını garanti eden birim test suitidir. |

---

## ⚙️ 2. Temel Portföy & Risk Formülleri

### A. Markowitz Portföy Getirisi & Riski
* **Portföy Getirisi:** $E[R_p] = \mathbf{w}^T \boldsymbol{\mu} = \sum w_i \mu_i$
* **Portföy Riski (Volatilite):** $\sigma_p = \sqrt{\mathbf{w}^T \boldsymbol{\Sigma} \mathbf{w}}$

### B. Sharpe Oranı (Sharpe Ratio)
$$\text{Sharpe Oranı} = \frac{E[R_p] - R_f}{\sigma_p}$$

### C. Value at Risk (VaR) & Conditional VaR (CVaR)
* **Historical VaR (95%):** Portföy getirilerinin en kötü %5'lik dilimdeki sınırı ($-\text{Percentile}_{5\%} \times \text{Sermaye}$).
* **Historical CVaR (Expected Shortfall):** VaR sınırını aşan durumlardaki ortalama zarar.

---

## 🐍 3. Kod Pratikleri Hile Sayfası (Cheat Sheet)

### A. Scipy Optimize İle Sharpe Oranı Maksimizasyonu
```python
from scipy.optimize import minimize

bounds = tuple((0.0, 1.0) for _ in range(num_assets))
constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0})

# SLSQP Algoritması ile optimizasyon
opt_result = minimize(min_func_sharpe, init_weights, method='SLSQP', bounds=bounds, constraints=constraints)
best_weights = opt_result.x
```
