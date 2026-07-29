import numpy as np
import pandas as pd

class VolatilityEngine:
    """
    Piyasa zaman serisinden 20 günlük yıllıklandırılmış oynaklığı (Annualized Volatility)
    hesaplayan ve risk rejimlerini sınıflandıran motor.
    """
    def __init__(self, trading_days: int = 252):
        self.trading_days = trading_days

    def calculate_annualized_volatility(self, log_returns: pd.Series) -> float:
        """
        Günlük standart sapmayı sqrt(252) ile çarparak yıllık volatilite yüzdesini hesaplar.
        """
        daily_std = log_returns.std()
        annual_vol = daily_std * np.sqrt(self.trading_days)
        return float(annual_vol)

    def classify_risk_regime(self, current_vol: float) -> dict:
        """
        Volatilite seviyesine göre piyasa risk rejimini sınıflandırır:
        - LOW_RISK    (Volatilite <= %15)
        - MEDIUM_RISK (%15 < Volatilite <= %30)
        - HIGH_RISK   (Volatilite > %30 -> Kriz / Aşırı Oynaklık)
        """
        vol_pct = current_vol * 100.0

        if vol_pct <= 15.0:
            regime = "LOW_RISK"
            desc = "Piyasa sakin ve kararlı (Düşük Oynaklık)."
        elif vol_pct <= 30.0:
            regime = "MEDIUM_RISK"
            desc = "Piyasa normal dalgalanma aralığında (Orta Oynaklık)."
        else:
            regime = "HIGH_RISK"
            desc = "Piyasada yüksek belirsizlik / Kriz Rejimi (Yüksek Oynaklık)."

        return {
            "annualized_volatility_pct": round(vol_pct, 2),
            "risk_regime": regime,
            "description": desc
        }

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_timeseries.csv")
    engine = VolatilityEngine()
    
    vol = engine.calculate_annualized_volatility(train_df['log_return'])
    regime_info = engine.classify_risk_regime(vol)

    print("\n--- PİYASA VOLATİLİTE VE RİSK ANALİZİ ---")
    print(f"Yıllıklandırılmış Oynaklık : %{regime_info['annualized_volatility_pct']}")
    print(f"Risk Rejimi                : {regime_info['risk_regime']}")
    print(f"Açıklama                   : {regime_info['description']}")