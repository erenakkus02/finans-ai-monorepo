# CHEATSHEET - Project 10: Digital Banking Intelligence Platform (DBIP) [Grand Capstone]

## 📌 Hızlı Başlangıç & Terminal Komutları

```powershell
# 1. 7/24 Arka Plan Akış Motorunu Başlatma (Terminal 1)
cd C:\Users\akkus\OneDrive\Desktop\finans\project-10-financial-ai-agent-dashboard
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
python src/dbip/data/background_market_daemon.py

# 2. Semrush-Styled Lüks Streamlit UI Terminali Başlatma (Terminal 2)
cd C:\Users\akkus\OneDrive\Desktop\finans\project-10-financial-ai-agent-dashboard
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
python -m streamlit run src/dashboard_app.py

# 3. FastAPI REST Mikroservisini Başlatma (Terminal 3)
cd C:\Users\akkus\OneDrive\Desktop\finans\project-10-financial-ai-agent-dashboard
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
python -m uvicorn app:app --app-dir src --reload

# 4. Birim Testleri Çalıştırma (Terminal 4)
cd C:\Users\akkus\OneDrive\Desktop\finans\project-10-financial-ai-agent-dashboard
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
python -m pytest tests/test_dbip_system.py
```

---

## 🏛️ Mimari ve 10-in-1 Entegrasyon Özeti

```mermaid
graph TD
    A[150+ Live Global Market Stream] --> B[Background Market Daemon]
    B --> C[(Docker TimescaleDB Port 5433)]
    C --> D[DBIP Feature Store]
    D --> E[Unified Financial AI Engine]
    E --> F1[PyTorch LSTM Forecast]
    E --> F2[Markowitz Quant & VaR]
    E --> F3[Credit Risk LightGBM]
    E --> F4[Fraud XGBoost Sentinel]
    E --> F5[Customer Churn & CLTV]
    E --> F6[Algo Backtest Engine]
    E --> F7[FinBERT Sentiment NLP]
    E --> G[Autonomous AI Agent Router]
    G --> H[Semrush & DexVision Executive UI]
    G --> I[FastAPI REST Microservice]
```

---

## 📊 Önemli Bağlantılar ve Portlar
- **Streamlit Executive Dashboard:** `http://localhost:8501`
- **FastAPI REST Service:** `http://localhost:8000/docs`
- **Docker TimescaleDB PostgreSQL:** `localhost:5433` (Kullanıcı: `postgres`, Şifre: `erenakkus02`)
