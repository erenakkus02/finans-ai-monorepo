import os
import numpy as np
import pandas as pd

class MultiAssetDatasetGenerator:
    """
    5 büyük teknoloji hissesinin (AAPL, NVDA, MSFT, AMZN, GOOGL) korelasyonlu
    günlük getirilerini ve 1.000 işlem günlük fiyat serilerini üreten sınıf.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)
        self.tickers = ['AAPL', 'NVDA', 'MSFT', 'AMZN', 'GOOGL']

    def generate_portfolio_data(self, n_days: int = 1000) -> pd.DataFrame:
        dates = pd.date_range(start="2022-01-01", periods=n_days, freq="B")
        
        # 1. Hisselerin Yıllık Beklenen Getirileri (Mu Vector)
        # NVDA: %35, AAPL: %18, MSFT: %20, AMZN: %15, GOOGL: %16
        annual_returns = np.array([0.18, 0.35, 0.20, 0.15, 0.16])
        daily_returns_mean = annual_returns / 252

        # 2. Hisselerin Yıllık Volatiliteleri (Standart Sapma)
        annual_vols = np.array([0.22, 0.45, 0.24, 0.28, 0.26])
        daily_vols = annual_vols / np.sqrt(252)

        # 3. Hisseler Arası Korelasyon Matrisi
        corr_matrix = np.array([
            [1.00, 0.65, 0.75, 0.60, 0.70], # AAPL
            [0.65, 1.00, 0.70, 0.55, 0.60], # NVDA
            [0.75, 0.70, 1.00, 0.65, 0.75], # MSFT
            [0.60, 0.55, 0.65, 1.00, 0.68], # AMZN
            [0.70, 0.60, 0.75, 0.68, 1.00]  # GOOGL
        ])

        # 4. Kovaryans Matrisi Oluşturma: Cov = Vol * Corr * Vol
        cov_matrix = np.outer(daily_vols, daily_vols) * corr_matrix

        # 5. Çok Değişkenli Normal Dağılımdan (Multivariate Normal) Günlük Getirileri Türetme
        daily_log_returns = np.random.multivariate_normal(daily_returns_mean, cov_matrix, size=n_days)

        # 6. Başlangıç Fiyatlarından Hisse Fiyat Serilerini Oluşturma ($100 baz fiyat)
        initial_prices = np.array([150.0, 200.0, 280.0, 130.0, 110.0])
        price_paths = initial_prices * np.exp(np.cumsum(daily_log_returns, axis=0))

        # DataFrame Oluşturma
        df_prices = pd.DataFrame(price_paths, index=dates, columns=self.tickers)
        df_prices.index.name = "date"
        return df_prices

    def save_data(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        df.to_csv(os.path.join(data_dir, "raw_multi_asset_prices.csv"))
        
        # Kronolojik %80 Train, %20 Test bölünmesi
        split_idx = int(len(df) * 0.8)
        train_df = df.iloc[:split_idx].copy()
        test_df = df.iloc[split_idx:].copy()

        train_df.to_csv(os.path.join(data_dir, "train_multi_asset_prices.csv"))
        test_df.to_csv(os.path.join(data_dir, "test_multi_asset_prices.csv"))
        
        return train_df, test_df

if __name__ == "__main__":
    generator = MultiAssetDatasetGenerator()
    df = generator.generate_portfolio_data()
    train, test = generator.save_data(df)
    
    print("\n--- ÇOKLU VARLIK PORTFÖY VERİ SETİ ÖZETİ ---")
    print(f"Hisseler               : {list(df.columns)}")
    print(f"Toplam İşlem Günü      : {len(df)}")
    print(f"Eğitim Seti (Train)    : {len(train)} Gün")
    print(f"Test Seti (Test)       : {len(test)} Gün")
    print("\nBaşlangıç Fiyatları ($):")
    print(df.iloc[0])
    print("\nSon Fiyatlar ($):")
    print(df.iloc[-1])