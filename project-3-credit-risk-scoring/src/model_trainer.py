import os
import joblib
import optuna
import logging
import lightgbm as lgb
import pandas as pd
from sklearn.metrics import roc_auc_score
from woe_transformer import WoETransformer

# Optuna loglarını azaltarak ekranı temiz tutuyoruz
optuna.logging.set_verbosity(optuna.logging.WARNING)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ModelTrainer")

class CreditModelTrainer:
    def __init__(self, data_dir: str = "data", model_dir: str = "models"):
        self.data_dir = data_dir
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

    def load_data(self) -> tuple:
        train_df = pd.read_csv(os.path.join(self.data_dir, "train_credit_data.csv"))
        test_df = pd.read_csv(os.path.join(self.data_dir, "test_credit_data.csv"))
        return train_df, test_df

    def optimize_hyperparameters(self, X_train: pd.DataFrame, y_train: pd.Series) -> dict:
        """
        Optuna kullanarak LightGBM için en iyi parametreleri arar.
        """
        logger.info("Optuna ile hiperparametre araması başlatılıyor...")

        def objective(trial):
            params = {
                'objective': 'binary',
                'metric': 'binary_logloss',
                'boosting_type': 'gbdt',
                'verbosity': -1,
                # Optuna'nın deneyeceği parametre aralıkları
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.2, log=True),
                'num_leaves': trial.suggest_int('num_leaves', 15, 63),
                'max_depth': trial.suggest_int('max_depth', 3, 8),
                'min_child_samples': trial.suggest_int('min_child_samples', 10, 50),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'random_state': 42
            }

            # 5-Fold Cross Validation yerine hızlılık açısından basit bir doğrulama seti kullanıyoruz
            # Gerçek hayatta K-Fold CV tercih edilir.
            train_data = lgb.Dataset(X_train, label=y_train)
            
            # Parametrelerle modeli eğit ve kaybı (logloss) döndür
            cv_results = lgb.cv(
                params,
                train_data,
                num_boost_round=100,
                nfold=3,
                stratified=True,
                callbacks=[lgb.early_stopping(stopping_rounds=10, verbose=False)]
            )
            
            # En son adımda elde edilen logloss ortalamasını al
            return cv_results['valid binary_logloss-mean'][-1]

        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=20) # 20 farklı kombinasyon deniyoruz
        
        logger.info(f"En iyi deneme kaybı: {study.best_value:.4f}")
        return study.best_params

    def train_and_evaluate(self):
        # 1. Veriyi yükle
        train_df, test_df = self.load_data()
        
        # Dönüştürülecek özellikleri seçelim
        feature_cols = ['age', 'income', 'emp_length', 'loan_amount', 'debt_to_income', 
                        'credit_history_length', 'historical_defaults', 'loan_intent']
        target_col = 'default'

        # 2. WoE Dönüşümü (Feature Engineering)
        logger.info("WoE dönüşümü uygulanıyor...")
        transformer = WoETransformer(cols_to_transform=feature_cols)
        transformer.fit(train_df, target_col)
        
        X_train_woe = transformer.transform(train_df)[feature_cols + ['loan_to_income']]
        y_train = train_df[target_col]
        
        X_test_woe = transformer.transform(test_df)[feature_cols + ['loan_to_income']]
        y_test = test_df[target_col]

        # 3. Parametre Optimizasyonu
        best_params = self.optimize_hyperparameters(X_train_woe, y_train)
        logger.info(f"Bulunan en iyi parametreler: {best_params}")

        # 4. En iyi parametrelerle modeli eğit
        logger.info("Final modeli eğitiliyor...")
        final_model = lgb.LGBMClassifier(**best_params, random_state=42, verbosity=-1)
        final_model.fit(X_train_woe, y_train)

        # 5. Test seti üzerinde değerlendir
        y_pred_proba = final_model.predict_proba(X_test_woe)[:, 1]
        auc_score = roc_auc_score(y_test, y_pred_proba)
        gini_score = 2 * auc_score - 1

        logger.info("=== EVALUATION RESULTS ===")
        logger.info(f"ROC-AUC Skoru : {auc_score:.4f}")
        logger.info(f"Gini Katsayısı: %{gini_score * 100:.2f}")

        # 6. Hem transformer'ı hem de modeli tek bir pakette kaydet
        # Canlıya çıktığımızda ham gelen veriyi önce bu transformer ile ezip sonra modele vereceğiz!
        model_assets = {
            'transformer': transformer,
            'model': final_model,
            'features': feature_cols + ['loan_to_income']
        }
        
        model_path = os.path.join(self.model_dir, "credit_risk_model_assets.joblib")
        joblib.dump(model_assets, model_path)
        logger.info(f"Model paket varlıkları şuraya kaydedildi: {model_path}")

if __name__ == "__main__":
    trainer = CreditModelTrainer()
    trainer.train_and_evaluate()