import os
import joblib
# pyrefly: ignore [missing-import]
import torch
# pyrefly: ignore [missing-import]
import torch.nn as nn
# pyrefly: ignore [missing-import]
import torch.optim as optim
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error, mean_absolute_error

from timeseries_preprocessor import TimeSeriesPreprocessor

# --- PyTorch LSTM Derin Öğrenme Ağ Mimarisi ---

class LSTMForecasterNet(nn.Module):
    """
    Geçmiş 30 günün fiyat dizisini alıp geleceğin fiyatını tahmin eden
    2 Katmanlı PyTorch LSTM Derin Öğrenme Ağ Mimarisi.
    """
    def __init__(self, input_size: int = 1, hidden_size: int = 64, num_layers: int = 2, output_size: int = 1):
        super(LSTMForecasterNet, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2
        )
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.fc(out[:, -1, :])
        return out

# --- Model Eğitici ve Değerlendirici Sınıf ---

class TimeSeriesModelEngine:
    def __init__(self, model_dir: str = "models"):
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

    def train_lstm(self, X_train: torch.Tensor, y_train: torch.Tensor, epochs: int = 50, lr: float = 0.001) -> LSTMForecasterNet:
        model = LSTMForecasterNet()
        criterion = nn.MSELoss()
        optimizer = optim.Adam(model.parameters(), lr=lr)

        model.train()
        print(f"\n--- PYTORCH LSTM EĞİTİMİ BAŞLADI ({epochs} Epoch) ---")
        for epoch in range(1, epochs + 1):
            optimizer.zero_grad()
            outputs = model(X_train)
            loss = criterion(outputs, y_train)
            loss.backward()
            optimizer.step()

            if epoch % 10 == 0 or epoch == 1:
                print(f"Epoch [{epoch}/{epochs}] - Loss (MSE): {loss.item():.6f}")

        return model

    def evaluate_models(self, train_df: pd.DataFrame, test_df: pd.DataFrame):
        preprocessor = TimeSeriesPreprocessor(sequence_length=30)
        X_train, y_train = preprocessor.fit_transform_train(train_df, feature_col="close_price")
        X_test, y_test = preprocessor.transform_test(test_df, feature_col="close_price")

        # 1. PyTorch LSTM Modelini Eğit (Çok Hızlı)
        lstm_model = self.train_lstm(X_train, y_train, epochs=50)
        
        # 2. Test Seti Üzerinde Tahmin Yap
        lstm_model.eval()
        with torch.no_grad():
            y_pred_scaled = lstm_model(X_test).numpy()

        y_pred_prices = preprocessor.scaler.inverse_transform(y_pred_scaled)
        y_test_prices = preprocessor.scaler.inverse_transform(y_test.numpy())

        # 3. İstatistiksel ARIMA (1,1,1) Hızlı Benchmarking (Tek Hamlede Tahmin)
        print("\n--- İSTATİSTİKSEL ARIMA (1,1,1) BENCHMARKING HIZLI EĞİTİLİYOR ---")
        arima_model = ARIMA(train_df['close_price'].values, order=(1, 1, 1))
        fit_arima = arima_model.fit()
        arima_preds = fit_arima.forecast(steps=len(y_test_prices))

        # 4. Metriklerin Hesaplanması (RMSE, MAE ve Directional Accuracy)
        rmse_lstm = np.sqrt(mean_squared_error(y_test_prices, y_pred_prices))
        mae_lstm = mean_absolute_error(y_test_prices, y_pred_prices)

        rmse_arima = np.sqrt(mean_squared_error(y_test_prices, arima_preds))
        mae_arima = mean_absolute_error(y_test_prices, arima_preds)

        # Directional Accuracy (Yönsel Doğruluk)
        actual_diff = np.diff(y_test_prices.flatten())
        pred_diff_lstm = np.diff(y_pred_prices.flatten())
        directional_acc_lstm = np.mean((actual_diff * pred_diff_lstm) > 0) * 100

        print("\n=== MODEL PERFORMANS KARŞILAŞTIRMASI (TEST SETİ) ===")
        print(f"PyTorch LSTM  -> RMSE: ${rmse_lstm:.2f} | MAE: ${mae_lstm:.2f} | Yön Doğruluğu (Directional Acc): %{directional_acc_lstm:.2f}")
        print(f"ARIMA Baseline-> RMSE: ${rmse_arima:.2f} | MAE: ${mae_arima:.2f}")

        # Model Varlıklarını Kaydet
        model_assets = {
            "preprocessor": preprocessor,
            "last_30_days_scaled": X_test[-1].numpy(),
            "scaler": preprocessor.scaler
        }
        
        torch.save(lstm_model.state_dict(), os.path.join(self.model_dir, "lstm_model.pth"))
        joblib.dump(model_assets, os.path.join(self.model_dir, "timeseries_assets.joblib"))
        print(f"\nModel varlıkları başarıyla kaydedildi!")

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_timeseries.csv")
    test_df = pd.read_csv("data/test_market_timeseries.csv")

    engine = TimeSeriesModelEngine()
    engine.evaluate_models(train_df, test_df)