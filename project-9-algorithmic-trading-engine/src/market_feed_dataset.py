import os
import numpy as np
import pandas as pd

class MarketFeedDatasetGenerator:
    """
    Algoritmik ticaret stratejilerini backtest etmek için 500 günlük OHLCV borsa verisi
    ve FinBERT günlük haber duygu skorlarını (CSI) üreten sınıf.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)

    def generate_feed(self, n_days: int = 500, initial_price: float = 150.0) -> pd.DataFrame:
        dates = pd.date_range(start="2023-01-01", periods=n_days, freq="B")
        
        # 1. Günlük Haber Duygu Skorları (FinBERT CSI: -1.0 ile +1.0 arası)
        csi_sentiment = np.random.normal(0.05, 0.35, size=n_days).clip(-1.0, 1.0)
        
        # 2. Günlük Getiriler (Haber duygusunun etkisi dahil)
        base_returns = np.random.normal(0.0005, 0.018, size=n_days)
        returns = base_returns + (csi_sentiment * 0.008) # Pozitif haber getiriyi artırır
        
        # 3. Kapanış Fiyatlarını Hesaplarken: Close = P_0 * exp(cumsum(returns))
        close_prices = initial_price * np.exp(np.cumsum(returns))
        
        # 4. OHLCV Mum Çubukları (Candlesticks) Oluşturma
        daily_volatility = np.random.uniform(0.005, 0.025, size=n_days)
        open_prices = close_prices * (1 + np.random.normal(0, 0.005, size=n_days))
        
        high_prices = np.maximum(open_prices, close_prices) * (1 + daily_volatility)
        low_prices = np.minimum(open_prices, close_prices) * (1 - daily_volatility)
        volume = np.random.exponential(scale=2000000, size=n_days) + 1000000

        df = pd.DataFrame({
            'date': dates,
            'open': np.round(open_prices, 2),
            'high': np.round(high_prices, 2),
            'low': np.round(low_prices, 2),
            'close': np.round(close_prices, 2),
            'volume': np.round(volume, 0),
            'finbert_csi': np.round(csi_sentiment, 4)
        })

        return df

    def save_data(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        df.to_csv(os.path.join(data_dir, "raw_market_feed.csv"), index=False)
        
        # Kronolojik %80 Train (Backtest), %20 Test (Out-of-sample)
        split_idx = int(len(df) * 0.8)
        train_df = df.iloc[:split_idx].copy()
        test_df = df.iloc[split_idx:].copy()

        train_df.to_csv(os.path.join(data_dir, "train_market_feed.csv"), index=False)
        test_df.to_csv(os.path.join(data_dir, "test_market_feed.csv"), index=False)
        
        return train_df, test_df

if __name__ == "__main__":
    generator = MarketFeedDatasetGenerator()
    df = generator.generate_feed()
    train, test = generator.save_data(df)
    
    print("\n--- OHLCV & SENTIMENT VERİ SETİ ÖZETİ ---")
    print(f"Toplam Seans Sayısı   : {len(df)} Gün")
    print(f"Backtest Eğri Süresi  : {len(train)} Gün ({train['date'].iloc[0].strftime('%Y-%m-%d')} - {train['date'].iloc[-1].strftime('%Y-%m-%d')})")
    print(f"Out-of-Sample Test    : {len(test)} Gün ({test['date'].iloc[0].strftime('%Y-%m-%d')} - {test['date'].iloc[-1].strftime('%Y-%m-%d')})")
    print(f"Başlangıç Kapanış     : ${df['close'].iloc[0]:.2f}")
    print(f"Zirve Fiyat (High Max): ${df['high'].max():.2f}")
    print(f"Son Kapanış           : ${df['close'].iloc[-1]:.2f}")