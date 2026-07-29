# Financial Fraud Detection System & Anomaly Analysis

An enterprise-grade hybrid transaction fraud detection microservice. Combines hard business rules, supervised gradient boosting (**XGBoost**), unsupervised anomaly detection (**Isolation Forest**), class balancing (**SMOTE**), experiment tracking (**MLflow**), and real-time REST scoring (**FastAPI**).

## 🚀 Key Features
1. **Hybrid Decision Engine**: Integrates hard business rules (e.g. physical speed impossibility), XGBoost probabilities, and Isolation Forest anomaly scores.
2. **Optimal Decision Threshold Search**: Replaces standard 50% threshold with PR-Curve F1-maximization (28.23%).
3. **SMOTE Oversampling**: Balances training data minority class while preserving untouched imbalanced test sets.
4. **MLflow Experiment Tracking**: Logs hyperparameters, PR-AUC, Recall, Precision, and model artifacts.
5. **FastAPI Serving**: Serves `/score-transaction` with Pydantic request validation under sub-50ms latency.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate Transaction Dataset
```bash
.venv\Scripts\python.exe src/transaction_dataset.py
```

### 3. Run Preprocessor & SMOTE Balancing
```bash
.venv\Scripts\python.exe src/fraud_preprocessor.py
```

### 4. Run Model Training & MLflow Logging
```bash
.venv\Scripts\python.exe src/model_trainer.py
```

### 5. Test Rule Engine Decisions
```bash
.venv\Scripts\python.exe src/fraud_rule_engine.py
```

### 6. Launch FastAPI REST Microservice
```bash
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
*Access interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`.*

### 7. Launch MLflow UI (Optional)
```bash
.venv\Scripts\mlflow.exe ui
```
*Access MLflow experiment tracking dashboard at `http://127.0.0.1:5000`.*

### 8. Execute Unit Test Suite
```bash
.venv\Scripts\python.exe -m pytest tests/
```
