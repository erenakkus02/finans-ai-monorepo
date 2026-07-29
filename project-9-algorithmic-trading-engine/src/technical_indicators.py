import pandas as pd
import numpy as np

class TechnicalIndicators:
    """
    RSI, MACD, Bollinger Bands ve Moving Average (SMA 50/200)
    göstergelerini pure Pandas/NumPy ile hesaplayan matematiksel sınıf.
    """
    
    @staticmethod
    def add_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
        """14 Günlük RSI (Relative Strength Index) Hesabı"""
        df = df.copy()
        delta = df['close'].diff()
        
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / (loss + 1e-8)
        df['rsi_14'] = 100 - (100 / (1 + rs))
        return df

    @staticmethod
    def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """MACD Çizgisi, Sinyal Çizgisi ve Histogram Hesabı"""
        df = df.copy()
        ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
        
        df['macd_line'] = ema_fast - ema_slow
        df['macd_signal'] = df['macd_line'].ewm(span=signal, adjust=False).mean()
        df['macd_hist'] = df['macd_line'] - df['macd_signal']
        return df

    @staticmethod
    def add_bollinger_bands(df: pd.DataFrame, window: int = 20, num_std: int = 2) -> pd.DataFrame:
        """20 Günlük Bollinger Bantları (Üst, Orta, Alt) Hesabı"""
        df = df.copy()
        df['bollinger_mid'] = df['close'].rolling(window=window).mean()
        std = df['close'].rolling(window=window).std()
        
        df['bollinger_upper'] = df['bollinger_mid'] + (std * num_std)
        df['bollinger_lower'] = df['bollinger_mid'] - (std * num_std)
        return df

    @staticmethod
    def add_moving_averages(df: pd.DataFrame) -> pd.DataFrame:
        """SMA 50 ve SMA 200 Hareketli Ortalamalar (Golden/Death Cross)"""
        df = df.copy()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        df['sma_200'] = df['close'].rolling(window=200).mean()
        return df

    @classmethod
    def add_all_indicators(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Tüm indikatörleri tek seferde ekleyen metod"""
        df = cls.add_rsi(df)
        df = cls.add_macd(df)
        df = cls.add_bollinger_bands(df)
        df = cls.add_moving_averages(df)
        return df

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_feed.csv")
    df_indicators = TechnicalIndicators.add_all_indicators(train_df)

    print("\n--- TEKNİK İNDİKATÖRLER EKLENDİ ---")
    print(f"Toplam Kolon Sayısı : {len(df_indicators.columns)}")
    print(f"Eklenen İndikatörler: {[c for c in df_indicators.columns if c not in train_df.columns]}")
    print("\nSon 5 Günlük İndikatör Değerleri:")
    print(df_indicators[['close', 'rsi_14', 'macd_line', 'macd_signal', 'bollinger_upper', 'bollinger_lower']].tail())