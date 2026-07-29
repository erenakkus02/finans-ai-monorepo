import os
import joblib
# pyrefly: ignore [missing-import]
import mlflow
# pyrefly: ignore [missing-import]
import mlflow.xgboost
# pyrefly: ignore [missing-import]
import mlflow.sklearn
import numpy as np
import pandas as pd
# pyrefly: ignore [missing-import]
from xgboost import XGBClassifier
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_recall_curve, auc, f1_score, recall_score, precision_score

from fraud_preprocessor import FraudPreprocessor

class FraudModelTrainer:
    def __init__(self, data_dir: str = "data", model_dir: str = "models"):
        self.data_dir = data_dir
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

        mlflow.set_experiment("Financial_Fraud_Detection_Experiment")

    def train_and_evaluate(self):
        train_df = pd.read_csv(os.path.join(self.data_dir, "train_transactions.csv"))
        test_df = pd.read_csv(os.path.join(self.data_dir, "test_transactions.csv"))

        preprocessor = FraudPreprocessor(sampling_strategy=0.3)
        X_train_res, y_train_res = preprocessor.fit_transform_train(train_df)
        X_test_scaled, y_test = preprocessor.transform_test(test_df)

        print("\n--- MLflow RUN BAŞLATILIYOR ---")
        with mlflow.start_run(run_name="XGBoost_OptimalThreshold_IsolationForest"):

            # 1. XGBoost Eğitimi
            print("1. XGBoost Sınıflandırıcı eğitiliyor...")
            xgb_model = XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                eval_metric="logloss"
            )
            xgb_model.fit(X_train_res, y_train_res)

            # 2. Isolation Forest Eğitimi
            print("2. Isolation Forest Anomali Dedektörü eğitiliyor...")
            iso_forest = IsolationForest(
                n_estimators=100,
                contamination=0.02,
                random_state=42
            )
            iso_forest.fit(X_train_res)

            # 3. Test Seti Üzerinde Olasılık Tahmini
            y_pred_proba = xgb_model.predict_proba(X_test_scaled)[:, 1]

            # 4. PR-AUC ve Optimum Karar Eşiği (Optimal Threshold) Bulma
            precision_arr, recall_arr, thresholds = precision_recall_curve(y_test, y_pred_proba)
            pr_auc = auc(recall_arr, precision_arr)
            
            # F1 skorunu maksimum yapan optimum karar eşiğini bulalım
            f1_scores = 2 * (precision_arr * recall_arr) / (precision_arr + recall_arr + 1e-8)
            best_idx = np.argmax(f1_scores)
            best_threshold = float(thresholds[best_idx]) if best_idx < len(thresholds) else 0.5
            
            # Optimum eşiğe göre sınıflandırma yapalım
            y_pred_binary = (y_pred_proba >= best_threshold).astype(int)

            f1 = f1_score(y_test, y_pred_binary)
            recall = recall_score(y_test, y_pred_binary)
            precision = precision_score(y_test, y_pred_binary)

            print("\n=== MODEL DEĞERLENDİRME SONUÇLARI (TEST SETİ) ===")
            print(f"Bulunan Optimum Karar Eşiği : %{best_threshold * 100:.2f}")
            print(f"PR-AUC Skoru (Ana Metrik)   : {pr_auc:.4f}")
            print(f"F1-Score                     : {f1:.4f}")
            print(f"Recall (Fraud Yakalama Oranı): %{recall * 100:.2f}")
            print(f"Precision (Yanlış Alarm)     : %{precision * 100:.2f}")

            # MLflow Loglama
            mlflow.log_param("optimal_threshold", best_threshold)
            mlflow.log_metric("pr_auc", pr_auc)
            mlflow.log_metric("f1_score", f1)
            mlflow.log_metric("recall", recall)
            mlflow.log_metric("precision", precision)

            # Model Varlıklarını Paketle
            model_assets = {
                "preprocessor": preprocessor,
                "xgb_model": xgb_model,
                "iso_forest": iso_forest,
                "optimal_threshold": best_threshold,
                "features": preprocessor.feature_cols
            }

            model_path = os.path.join(self.model_dir, "fraud_model_assets.joblib")
            joblib.dump(model_assets, model_path)
            print(f"\nModel varlıkları başarıyla kaydedildi: {model_path}")

if __name__ == "__main__":
    trainer = FraudModelTrainer()
    trainer.train_and_evaluate()