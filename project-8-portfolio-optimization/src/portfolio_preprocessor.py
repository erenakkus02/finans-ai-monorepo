import numpy as np
import pandas as pd

class PortfolioPreprocessor:
    """
    Hisse fiyat verilerinden logaritmik getirileri, yıllıklandırılmış beklenen getiri
    ve kovaryans matrisini hesaplayan analitik ön işleme sınıfı.
    """
    def __init__(self, trading_days: int = 252):
        self.trading_days = trading_days

    def process_prices(self, df_prices: pd.DataFrame) -> dict:
        # 1. Günlük Logaritmik Getiriler (r_t = ln(P_t / P_t-1))
        log_returns = np.log(df_prices / df_prices.shift(1)).dropna()

        # 2. Yıllıklandırılmış Beklenen Getiri Vektörü (Mu Vector)
        mean_returns = log_returns.mean() * self.trading_days

        # 3. Yıllıklandırılmış Kovaryans Matrisi (Sigma Matrix)
        cov_matrix = log_returns.cov() * self.trading_days

        # 4. Yıllıklandırılmış Bireysel Volatiliteler (Riskler)
        annual_vols = log_returns.std() * np.sqrt(self.trading_days)

        return {
            "log_returns": log_returns,
            "mean_returns": mean_returns,
            "cov_matrix": cov_matrix,
            "annual_vols": annual_vols
        }

    def calculate_portfolio_performance(self, weights: np.ndarray, mean_returns: pd.Series, cov_matrix: pd.DataFrame, risk_free_rate: float = 0.05) -> tuple:
        """
        Verilen ağırlık vektörüne (w) göre portföyün Getirisini, Riskini (Volatilite)
        ve Sharpe Oranını hesaplar.
        """
        portfolio_return = np.sum(mean_returns * weights)
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility

        return portfolio_return, portfolio_volatility, sharpe_ratio

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_multi_asset_prices.csv", index_col="date")
    preprocessor = PortfolioPreprocessor()
    stats = preprocessor.process_prices(train_df)

    print("\n--- YILLIKLANDIRILMIŞ BEKLENEN GETİRİLER (Mu Vector) ---")
    print(np.round(stats['mean_returns'] * 100, 2).astype(str) + " %")

    print("\n--- YILLIKLANDIRILMIŞ BİREYSEL RİSKLER (Volatiliteler) ---")
    print(np.round(stats['annual_vols'] * 100, 2).astype(str) + " %")

    print("\n--- YILLIKLANDIRILMIŞ KOVARYANS MATRİSİ (Sigma) ---")
    print(np.round(stats['cov_matrix'], 4))