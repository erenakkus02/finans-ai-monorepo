import pandas as pd
import numpy as np
from technical_indicators import TechnicalIndicators

class HybridTradingStrategy:
    """
    Teknik İndikatörleri (RSI, MACD) ve FinBERT NLP Haber Duygu Skorlarını (CSI)
    birleştirerek AL (+1), SAT (-1) ve TUT (0) emri üreten Hibrit Sinyal Motoru.
    """
    def __init__(self, rsi_buy_thresh: float = 45.0, rsi_sell_thresh: float = 75.0, csi_thresh: float = 0.15):
        self.rsi_buy_thresh = rsi_buy_thresh
        self.rsi_sell_thresh = rsi_sell_thresh
        self.csi_thresh = csi_thresh

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        # Önce teknik indikatörleri ekleyelim
        df_ind = TechnicalIndicators.add_all_indicators(df)
        
        signals = np.zeros(len(df_ind)) # 0: HOLD, 1: BUY, -1: SELL
        
        for i in range(1, len(df_ind)):
            rsi = df_ind['rsi_14'].iloc[i]
            macd_hist = df_ind['macd_hist'].iloc[i]
            csi = df_ind['finbert_csi'].iloc[i]
            
            # NaN kontrolü (İlk günlerde indikatörler henüz hesaplanamamış olabilir)
            if np.isnan(rsi) or np.isnan(macd_hist):
                continue

            # 🟢 AL SİNYALİ (BUY) KURALI
            # RSI ucuz bölgesindeyse VE (MACD pozitifse VEYA FinBERT haberi olumluysa)
            if (rsi <= self.rsi_buy_thresh or macd_hist > 0) and csi >= self.csi_thresh:
                signals[i] = 1

            # 🔴 SAT SİNYALİ (SELL) KURALI
            # RSI aşırı alım/şişme bölgesindeyse VEYA (MACD negatifse VE haberler olumsuzsa)
            elif (rsi >= self.rsi_sell_thresh or macd_hist < 0) and csi <= -self.csi_thresh:
                signals[i] = -1

        df_ind['signal'] = signals
        return df_ind

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_feed.csv")
    strategy = HybridTradingStrategy()
    df_signals = strategy.generate_signals(train_df)

    print("\n--- HİBRİT SİNYAL DAĞILIMI (400 SEANS) ---")
    print(df_signals['signal'].value_counts().rename({0: 'TUT (HOLD)', 1: 'AL (BUY)', -1: 'SAT (SELL)'}))