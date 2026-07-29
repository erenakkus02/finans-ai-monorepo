import pandas as pd
from sklearn.preprocessing import RobustScaler
# pyrefly: ignore [missing-import]
from imblearn.over_sampling import SMOTE

class FraudPreprocessor:
    """
    İşlem verilerini ölçekleyen ve Eğitim seti üzerinde SMOTE ile 
    aşırı sınıf dengesizliğini ortadan kaldırarak canlı tahmine hazırlayan preprocessor.
    """
    def __init__(self, target_col: str = "is_fraud", sampling_strategy: float = 0.3):
        self.target_col = target_col
        self.sampling_strategy = sampling_strategy
        self.scaler = RobustScaler()
        self.smote = SMOTE(sampling_strategy=self.sampling_strategy, random_state=42)
        self.feature_cols = None

    def fit_transform_train(self, train_df: pd.DataFrame) -> tuple:
        self.feature_cols = [c for c in train_df.columns if c != self.target_col]
        
        X_train = train_df[self.feature_cols]
        y_train = train_df[self.target_col]

        X_train_scaled = self.scaler.fit_transform(X_train)

        print(f"SMOTE Öncesi Train Seti -> Normal: {(y_train == 0).sum()}, Fraud: {(y_train == 1).sum()}")
        X_train_res, y_train_res = self.smote.fit_resample(X_train_scaled, y_train)
        print(f"SMOTE Sonrası Train Seti -> Normal: {(y_train_res == 0).sum()}, Fraud: {(y_train_res == 1).sum()}")

        X_train_res_df = pd.DataFrame(X_train_res, columns=self.feature_cols)
        return X_train_res_df, y_train_res

    def transform_test(self, test_df: pd.DataFrame) -> tuple:
        X_test = test_df[self.feature_cols]
        y_test = test_df[self.target_col]

        X_test_scaled = self.scaler.transform(X_test)
        X_test_scaled_df = pd.DataFrame(X_test_scaled, columns=self.feature_cols)

        return X_test_scaled_df, y_test

    def transform_inference(self, df_raw: pd.DataFrame) -> pd.DataFrame:
        """
        Canlı API/Inference sırasında gelen (is_fraud kolonu olmayan) 
        ham harcama verisini ölçekler.
        """
        X_infer = df_raw[self.feature_cols]
        X_scaled = self.scaler.transform(X_infer)
        return pd.DataFrame(X_scaled, columns=self.feature_cols)

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_transactions.csv")
    test_df = pd.read_csv("data/test_transactions.csv")

    preprocessor = FraudPreprocessor()
    X_train_res, y_train_res = preprocessor.fit_transform_train(train_df)
    X_test_scaled, y_test = preprocessor.transform_test(test_df)
    print("\n--- ÖN İŞLEME BAŞARIYLA TAMAMLANDI ---")