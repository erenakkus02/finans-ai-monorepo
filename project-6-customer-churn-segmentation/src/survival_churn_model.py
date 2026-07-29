import os
import joblib
import pandas as pd
import numpy as np
# pyrefly: ignore [missing-import]
from lifelines import KaplanMeierFitter, CoxPHFitter
# pyrefly: ignore [missing-import]
from catboost import CatBoostClassifier
from sklearn.metrics import roc_auc_score, f1_score

class SurvivalChurnModelEngine:
    """
    Kaplan-Meier Sağkalım Eğrisi, Cox Proportional Hazards Tehlike Oranı
    ve CatBoost Sınıflandırıcı ile terk analizi yapan hibrit modül.
    """
    def __init__(self, model_dir: str = "models"):
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

        self.kmf = KaplanMeierFitter()
        self.cph = CoxPHFitter()
        self.cat_model = CatBoostClassifier(
            iterations=200,
            depth=5,
            learning_rate=0.05,
            verbose=0,
            random_seed=42
        )
        self.feature_cols = [
            'age', 'tenure_months', 'balance', 'num_products', 
            'has_credit_card', 'is_active_member', 'recency_days', 
            'frequency_year', 'monetary_value'
        ]

    def fit_survival_analysis(self, df: pd.DataFrame):
        """
        Kaplan-Meier ve Cox Proportional Hazards modellerini eğitir.
        """
        print("\n--- 1. KAPLAN-MEIER SAĞKALIM EĞRİSİ HESAPLANAN DİLİMLER ---")
        # Event: churn (1: Terk, 0: Sağkalım), Duration: duration_months
        self.kmf.fit(durations=df['duration_months'], event_observed=df['churn'])
        
        # Belirli aylardaki sağkalım olasılıkları
        timeline_months = [6, 12, 24, 36, 60]
        for m in timeline_months:
            prob = self.kmf.predict(m)
            print(f" - {m}. Ayda Bankada Kalma (Sağkalım) Olasılığı: %{prob * 100:.2f}")

        print("\n--- 2. COX PROPORTIONAL HAZARDS (TEHLİKE ORANI) ANALİZİ ---")
        # CoxPH için gerekli sütunları seçelim
        cox_cols = self.feature_cols + ['duration_months', 'churn']
        df_cox = df[cox_cols].copy()
        
        self.cph.fit(df_cox, duration_col='duration_months', event_col='churn')
        
        # Hazard Ratios (Tehlike Oranları: e^coef)
        summary = self.cph.summary[['coef', 'exp(coef)', 'p']]
        summary.columns = ['Katsayı (coef)', 'Tehlike Oranı (Hazard Ratio)', 'p-değeri']
        print(summary.head(5))

    def train_catboost_classifier(self, train_df: pd.DataFrame, test_df: pd.DataFrame):
        """
        CatBoost Sınıflandırıcıyı eğitir ve test seti üzerinde değerlendirir.
        """
        print("\n--- 3. CATBOOST CHURN SINIFLANDIRICI EĞİTİMİ ---")
        X_train = train_df[self.feature_cols]
        y_train = train_df['churn']
        
        X_test = test_df[self.feature_cols]
        y_test = test_df['churn']

        self.cat_model.fit(X_train, y_train)

        y_pred_proba = self.cat_model.predict_proba(X_test)[:, 1]
        y_pred_binary = self.cat_model.predict(X_test)

        auc_score = roc_auc_score(y_test, y_pred_proba)
        f1 = f1_score(y_test, y_pred_binary)

        print(f"CatBoost ROC-AUC Skoru: {auc_score:.4f}")
        print(f"CatBoost F1-Score    : {f1:.4f}")

        # Varlıkları Kaydet
        model_assets = {
            "kmf": self.kmf,
            "cph": self.cph,
            "cat_model": self.cat_model,
            "features": self.feature_cols
        }
        
        model_path = os.path.join(self.model_dir, "survival_churn_assets.joblib")
        joblib.dump(model_assets, model_path)
        print(f"\nModel varlıkları şuraya kaydedildi: {model_path}")

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_banking_customers.csv")
    test_df = pd.read_csv("data/test_banking_customers.csv")

    engine = SurvivalChurnModelEngine()
    engine.fit_survival_analysis(train_df)
    engine.train_catboost_classifier(train_df, test_df)