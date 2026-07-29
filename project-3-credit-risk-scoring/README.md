# Credit Risk Scoring & Probability of Default (PD) Modeling

A production-grade, Basel III/IV compliant credit risk scoring API. The system estimates the Probability of Default (PD) for loan applicants, maps it to a standard Credit Score (300-850), and explains decisions in real-time using Shapley Additive exPlanations (SHAP).

## 🚀 Key Features
1. **Basel-Compliant Feature Engineering**: Weight of Evidence (WoE) transformation and Information Value (IV) selection to ensure transparency and linearity.
2. **LightGBM Classifier**: Gradient boosted decision trees optimized with Optuna Bayesian hyperparameter search.
3. **SHAP Explainability (XAI)**: Locally attributes risk contribution points (+ or - log-odds) for each input feature.
4. **FastAPI Serving**: Serves real-time inference on a `/predict` endpoint validated with Pydantic request models.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
# Activate virtual environment
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Generate and Split Credit Dataset
Generates a 10,000-applicant credit history dataset and splits it into Train/Test folds:
```bash
.venv\Scripts\python.exe src/credit_dataset.py
```

### 3. Run Model Training & Parameter Optimization
Trains the model utilizing the WoE Transformer, runs Optuna parameter searches, and evaluates the final scorecard:
```bash
.venv\Scripts\python.exe src/model_trainer.py
```
*Outputs: `Gini Coefficient` evaluation and saves `models/credit_risk_model_assets.joblib`.*

### 4. Run the FastAPI Server
Exposes the machine learning pipelines as a high-performance web service:
```bash
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
*Access Swagger Interactive UI docs at `http://127.0.0.1:8000/docs`.*

### 5. Run the Test Suite
Validates endpoint routing, default classification logic, and validation bounds:
```bash
.venv\Scripts\python.exe -m pytest tests/
```
