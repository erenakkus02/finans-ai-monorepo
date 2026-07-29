import os
import numpy as np
import pandas as pd

class MarketTimeSeriesGenerator:
    """
    Geometrik Brownian Hareketi (GBM) ve volatilite kümelenmesi ile
    5 yıllık (1.250 işlem günü) borsa zaman serisi verisini simüle eden sınıf.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)

    def generate_series(self, n_days: int = 1250, initial_price: float = 100.0) -> pd.DataFrame:
        dates = pd.date_range(start="2021-01-01", periods=n_days, freq="B") # "B": Business Days (İş günleri)
        
        # 1. Volatilitenin rejim değiştirmesi (Low/High Volatility Regimes)
        vol_regime = np.random.choice([0.01, 0.025], size=n_days, p=[0.85, 0.15])
        
        # 2. Günlük logaritmik getiriler (Şoklar ve Trend)
        drift = 0.0004 # Yıllık ~%10 yukarı trend eğilimi
        shocks = np.random.normal(0, 1, size=n_days)
        log_returns = drift + vol_regime * shocks
        
        # 3. Fiyat serisini birikimli toplamla türetiyoruz: P_t = P_0 * exp(sum(log_returns))
        prices = initial_price * np.exp(np.cumsum(log_returns))
        
        # İşlem hacmi (Volume)
        volume = np.random.exponential(scale=1000000, size=n_days) + 500000
        
        df = pd.DataFrame({
            'date': dates,
            'close_price': np.round(prices, 2),
            'log_return': np.round(log_returns, 6),
            'volume': np.round(volume, 0)
        })

        # 4. 20 Günlük Hareketli Yıllıklandırılmış Oynaklık (Annualized Volatility)
        df['rolling_vol_20d'] = df['log_return'].rolling(window=20).std() * np.sqrt(252)
        df['rolling_vol_20d'] = df['rolling_vol_20d'].bfill() # İlk 20 gündeki NaN değerleri dolduralım

        return df

    def save_data(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        df.to_csv(os.path.join(data_dir, "raw_market_timeseries.csv"), index=False)
        
        # Zaman serilerinde rastgele bölme (random split) YAPILMAZ!
        # Kronolojik sıra bozulmadan %80 Train, %20 Test bölünür.
        split_idx = int(len(df) * 0.8)
        train_df = df.iloc[:split_idx].copy()
        test_df = df.iloc[split_idx:].copy()

        train_df.to_csv(os.path.join(data_dir, "train_market_timeseries.csv"), index=False)
        test_df.to_csv(os.path.join(data_dir, "test_market_timeseries.csv"), index=False)
        
        return train_df, test_df

if __name__ == "__main__":
    generator = MarketTimeSeriesGenerator()
    df = generator.generate_series()
    train, test = generator.save_data(df)
    
    print("\n--- ZAMAN SERİSİ VERİ SETİ ÖZETİ ---")
    print(f"Toplam İşlem Günü Sayısı : {len(df)}")
    print(f"Eğitim Seti (Train)      : {len(train)} Gün (Tarih: {train['date'].iloc[0].strftime('%Y-%m-%d')} - {train['date'].iloc[-1].strftime('%Y-%m-%d')})")
    print(f"Test Seti (Test)         : {len(test)} Gün (Tarih: {test['date'].iloc[0].strftime('%Y-%m-%d')} - {test['date'].iloc[-1].strftime('%Y-%m-%d')})")
    print(f"Başlangıç Fiyatı         : ${df['close_price'].iloc[0]:.2f}")
    print(f"Son Fiyat                : ${df['close_price'].iloc[-1]:.2f}")