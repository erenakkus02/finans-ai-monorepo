import pandas as pd
import numpy as np
# pyrefly: ignore [missing-import]
import torch
from sklearn.preprocessing import MinMaxScaler
from statsmodels.tsa.stattools import adfuller

class TimeSeriesPreprocessor:
    """
    Augmented Dickey-Fuller (ADF) durağanlık testi yapan, MinMaxScaler ölçeklemesi
    ve PyTorch LSTM için 30 günlük kayan pencere (sliding window) üreten sınıf.
    """
    def __init__(self, sequence_length: int = 30):
        self.sequence_length = sequence_length
        self.scaler = MinMaxScaler(feature_range=(-1, 1))

    def check_stationarity(self, series: pd.Series, series_name: str = "Series"):
        result = adfuller(series.dropna())
        adf_stat = result[0]
        p_value = result[1]
        
        print(f"\n--- ADF DURAĞANLIK TESTİ ( {series_name} ) ---")
        print(f"ADF İstatistik Değeri: {adf_stat:.4f}")
        print(f"p-değeri (p-value)    : {p_value:.6f}")
        
        if p_value < 0.05:
            print("✅ Sonuç: Veri DURAĞANDIR (Stationary). Modele güvenle verilebilir!")
        else:
            print("❌ Sonuç: Veri DURAĞAN DEĞİLDİR (Non-Stationary). Fark alma/Log getiri şart!")

    def create_sliding_windows(self, data_array: np.ndarray) -> tuple:
        X, y = [], []
        for i in range(len(data_array) - self.sequence_length):
            X.append(data_array[i : i + self.sequence_length])
            y.append(data_array[i + self.sequence_length])
            
        X = np.array(X) # Shape: (Batch, 30, 1)
        y = np.array(y) # Shape: (Batch, 1)

        # PyTorch 3D Tensor dönüşümü: (Batch, 30, 1) ve (Batch, 1)
        X_tensor = torch.tensor(X, dtype=torch.float32)
        y_tensor = torch.tensor(y, dtype=torch.float32)

        return X_tensor, y_tensor

    def fit_transform_train(self, train_df: pd.DataFrame, feature_col: str = "close_price") -> tuple:
        self.check_stationarity(train_df['close_price'], "Ham Kapanış Fiyatı")
        self.check_stationarity(train_df['log_return'], "Logaritmik Günlük Getiri")

        vals = train_df[[feature_col]].values
        scaled_vals = self.scaler.fit_transform(vals)

        X_train_tensor, y_train_tensor = self.create_sliding_windows(scaled_vals)
        return X_train_tensor, y_train_tensor

    def transform_test(self, test_df: pd.DataFrame, feature_col: str = "close_price") -> tuple:
        vals = test_df[[feature_col]].values
        scaled_vals = self.scaler.transform(vals)
        X_test_tensor, y_test_tensor = self.create_sliding_windows(scaled_vals)
        return X_test_tensor, y_test_tensor

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_timeseries.csv")
    test_df = pd.read_csv("data/test_market_timeseries.csv")

    preprocessor = TimeSeriesPreprocessor(sequence_length=30)
    X_train, y_train = preprocessor.fit_transform_train(train_df)
    X_test, y_test = preprocessor.transform_test(test_df)

    print("\n--- DÜZELTİLMİŞ PYTORCH 3D TENSOR BOYUTLARI ---")
    print(f"Eğitim Girdi Matrisi  (X_train) : {X_train.shape} -> (Batch, 30 Gün, 1 Özellik)")
    print(f"Eğitim Hedef Matrisi (y_train) : {y_train.shape}")