import numpy as np
import pandas as pd
from scipy.stats import norm

class VaRRiskEngine:
    """
    Tarihsel (Historical) ve Parametrik (Parametric) Value at Risk (VaR)
    ile Conditional VaR (CVaR / Expected Shortfall) risklerini Dolar bazında hesaplayan sınıf.
    """
    def __init__(self, portfolio_value: float = 1000000.0):
        self.portfolio_value = portfolio_value

    def calculate_var_cvar(self, portfolio_returns: pd.Series, confidence_level: float = 0.95) -> dict:
        """
        %95 ve %99 Güven Düzeyinde 1 Günlük Olası Maksimum Zararı (VaR)
        ve Kriz Anındaki Ortalama Yıkıcı Zararı (CVaR) hesaplar.
        """
        alpha = 1.0 - confidence_level

        # 1. Tarihsel VaR (Historical VaR - Yüzdelik Dilim)
        hist_var_pct = np.percentile(portfolio_returns, alpha * 100)
        hist_var_dollar = abs(hist_var_pct) * self.portfolio_value

        # 2. Tarihsel CVaR (Expected Shortfall - VaR'ı Aşan Durumlardaki Ortalama Zarar)
        cvar_returns = portfolio_returns[portfolio_returns <= hist_var_pct]
        hist_cvar_pct = cvar_returns.mean()
        hist_cvar_dollar = abs(hist_cvar_pct) * self.portfolio_value

        # 3. Parametrik VaR (Normal Dağılım Varsayımı)
        mu = portfolio_returns.mean()
        sigma = portfolio_returns.std()
        z_score = norm.ppf(confidence_level)
        param_var_pct = (z_score * sigma) - mu
        param_var_dollar = param_var_pct * self.portfolio_value

        return {
            "confidence_level_pct": confidence_level * 100,
            "portfolio_value_dollar": self.portfolio_value,
            "historical_var_dollar": round(hist_var_dollar, 2),
            "historical_cvar_dollar": round(hist_cvar_dollar, 2),
            "parametric_var_dollar": round(param_var_dollar, 2)
        }

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_multi_asset_prices.csv", index_col="date")
    log_returns = np.log(train_df / train_df.shift(1)).dropna()

    # Maksimum Sharpe Portföyü Ağırlıkları (%79.88 AAPL, %20.12 NVDA)
    weights = np.array([0.7988, 0.2012, 0.0, 0.0, 0.0])
    portfolio_daily_returns = log_returns.dot(weights)

    engine = VaRRiskEngine(portfolio_value=1000000.0) # 1 Milyon Dolar Portföy
    var_95 = engine.calculate_var_cvar(portfolio_daily_returns, confidence_level=0.95)
    var_99 = engine.calculate_var_cvar(portfolio_daily_returns, confidence_level=0.99)

    print("\n--- ⚠️ 1 MİLYON $ PORTFÖY İÇİN RİSK ANALİZİ (VaR & CVaR) ---")
    print(f"%95 Güvenle 1 Günlük Maksimum Zarar (Historical VaR) : ${var_95['historical_var_dollar']}")
    print(f"%95 Güvenle Kriz Anı Ortalama Zarar (Historical CVaR): ${var_95['historical_cvar_dollar']}")
    print(f"%99 Güvenle 1 Günlük Maksimum Zarar (Historical VaR) : ${var_99['historical_var_dollar']}")