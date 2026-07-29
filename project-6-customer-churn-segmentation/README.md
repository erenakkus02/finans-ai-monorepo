# Retail Banking Customer Segmentation, Churn Prediction & Survival Analysis

An enterprise-grade customer intelligence microservice for retail banking and fintech. Combines **RFM Scoring**, **K-Means Clustering**, **Survival Analysis (Kaplan-Meier & Cox Proportional Hazards)**, **CatBoost Classification**, **Customer Lifetime Value (CLTV)** calculation, and **FastAPI** REST serving.

## 🚀 Key Features
1. **RFM Segmentation Engine**: Calculates Recency, Frequency, and Monetary scores (1-5) and clusters customers using K-Means into actionable segments (`AT_RISK`, `LOYAL`, `CHAMPIONS`, `HIBERNATING`).
2. **Survival Analysis Engine**: Computes Kaplan-Meier survival curves ($S(t)$) and CoxPH Hazard Ratios ($e^{\beta}$) to model *when* customers churn over time.
3. **CLTV Calculator**: Projects 3-year individual Net Present Value (NPV) using monthly margin, survival probabilities, and discount rate.
4. **FastAPI Microservice**: Serves `/analyze-customer` returning RFM scores, projected CLTV, survival timelines, and retention action rules (`HIGH_PRIORITY` VIP routing).

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate Banking Customer Dataset
```bash
.venv\Scripts\python.exe src/banking_customer_dataset.py
```

### 3. Run RFM & K-Means Segmentation
```bash
.venv\Scripts\python.exe src/customer_segmentation.py
```

### 4. Run Survival Analysis & CatBoost Training
```bash
.venv\Scripts\python.exe src/survival_churn_model.py
```

### 5. Test CLTV Calculator
```bash
.venv\Scripts\python.exe src/cltv_calculator.py
```

### 6. Launch FastAPI REST Microservice
```bash
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
*Access interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`.*

### 7. Execute Unit Test Suite
```bash
.venv\Scripts\python.exe -m pytest tests/
```
