# Financial Market Sentiment Analysis with BERT & Transformers

A production-grade NLP pipeline that ingests financial headlines, press releases, and earnings call excerpts, performs deep learning sentiment analysis using **FinBERT (ProsusAI/finbert)**, calculates a Composite Sentiment Index (CSI), and generates actionable trading signals (`BUY`, `SELL`, `HOLD`).

## 🚀 Key Features
1. **FinBERT Transformer Integration**: Utilizes PyTorch and Hugging Face `AutoModelForSequenceClassification` pre-trained on domain-specific financial corpus.
2. **Composite Sentiment Index (CSI)**: Aggregates multiple headline probabilities into a unified $-1.0$ to $+1.0$ sentiment score.
3. **Automated Signal Engine**: Maps sentiment indices to rule-based trading recommendations (`BUY`, `SELL`, `HOLD`).
4. **FastAPI Microservice**: High-performance REST API with Pydantic request validation and interactive Swagger UI documentation.

---

## 🛠️ Step-by-Step Execution Guide

### 1. Set Up Environment & Install Dependencies
```bash
# Activate virtual environment
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.venv\Scripts\activate

# Install PyTorch CPU & Hugging Face requirements
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

### 2. Generate Benchmark Dataset
```bash
.venv\Scripts\python.exe src/dataset_loader.py
```

### 3. Run FinBERT Sentiment Classifier
```bash
.venv\Scripts\python.exe src/finbert_classifier.py
```

### 4. Run Trading Signal Generator
```bash
.venv\Scripts\python.exe src/signal_generator.py
```

### 5. Launch FastAPI REST Service
```bash
.venv\Scripts\python.exe -m uvicorn app:app --app-dir src --reload
```
*Access interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`.*

### 6. Execute Unit Test Suite
```bash
.venv\Scripts\python.exe -m pytest tests/
```
