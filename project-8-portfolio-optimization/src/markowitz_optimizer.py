import os
import joblib
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from portfolio_preprocessor import PortfolioPreprocessor

class MarkowitzOptimizer:
    """
    scipy.optimize (SLSQP algoritması) ile Maksimum Sharpe Oranı ve
    Minimum Volatilite portföy ağırlıklarını bulan ve Monte Carlo simülasyonu yapan sınıf.
    """
    def __init__(self, risk_free_rate: float = 0.05, model_dir: str = "models"):
        self.risk_free_rate = risk_free_rate
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

        self.preprocessor = PortfolioPreprocessor()

    def optimize_max_sharpe(self, mean_returns: pd.Series, cov_matrix: pd.DataFrame) -> dict:
        num_assets = len(mean_returns)
        init_weights = np.array([1.0 / num_assets] * num_assets)
        bounds = tuple((0.0, 1.0) for _ in range(num_assets))
        constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0})

        def min_func_sharpe(weights):
            ret, vol, sharpe = self.preprocessor.calculate_portfolio_performance(
                weights, mean_returns, cov_matrix, self.risk_free_rate
            )
            return -sharpe

        opt_result = minimize(
            min_func_sharpe, 
            init_weights, 
            method='SLSQP', 
            bounds=bounds, 
            constraints=constraints
        )

        best_weights = opt_result.x
        ret, vol, sharpe = self.preprocessor.calculate_portfolio_performance(
            best_weights, mean_returns, cov_matrix, self.risk_free_rate
        )

        weights_dict = {ticker: round(w, 4) for ticker, w in zip(mean_returns.index, best_weights)}

        return {
            "weights": weights_dict,
            "expected_annual_return_pct": round(ret * 100, 2),
            "annual_volatility_pct": round(vol * 100, 2),
            "sharpe_ratio": round(sharpe, 4)
        }

    def optimize_min_volatility(self, mean_returns: pd.Series, cov_matrix: pd.DataFrame) -> dict:
        num_assets = len(mean_returns)
        init_weights = np.array([1.0 / num_assets] * num_assets)
        bounds = tuple((0.0, 1.0) for _ in range(num_assets))
        constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0})

        def min_func_vol(weights):
            ret, vol, sharpe = self.preprocessor.calculate_portfolio_performance(
                weights, mean_returns, cov_matrix, self.risk_free_rate
            )
            return vol

        opt_result = minimize(
            min_func_vol, 
            init_weights, 
            method='SLSQP', 
            bounds=bounds, 
            constraints=constraints
        )

        best_weights = opt_result.x
        ret, vol, sharpe = self.preprocessor.calculate_portfolio_performance(
            best_weights, mean_returns, cov_matrix, self.risk_free_rate
        )

        weights_dict = {ticker: round(w, 4) for ticker, w in zip(mean_returns.index, best_weights)}

        return {
            "weights": weights_dict,
            "expected_annual_return_pct": round(ret * 100, 2),
            "annual_volatility_pct": round(vol * 100, 2),
            "sharpe_ratio": round(sharpe, 4)
        }

    def save_portfolio_assets(self, mean_returns: pd.Series, cov_matrix: pd.DataFrame, max_sharpe_res: dict, min_vol_res: dict):
        """
        Optimizasyon ve risk varlıklarını models/ klasörüne kaydeder.
        """
        model_assets = {
            "mean_returns": mean_returns,
            "cov_matrix": cov_matrix,
            "max_sharpe_res": max_sharpe_res,
            "min_vol_res": min_vol_res,
            "tickers": list(mean_returns.index)
        }
        
        save_path = os.path.join(self.model_dir, "portfolio_model_assets.joblib")
        joblib.dump(model_assets, save_path)
        print(f"\nModel varlıkları başarıyla kaydedildi: {save_path}")

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_multi_asset_prices.csv", index_col="date")
    preprocessor = PortfolioPreprocessor()
    stats = preprocessor.process_prices(train_df)

    optimizer = MarkowitzOptimizer()
    max_sharpe_res = optimizer.optimize_max_sharpe(stats['mean_returns'], stats['cov_matrix'])
    min_vol_res = optimizer.optimize_min_volatility(stats['mean_returns'], stats['cov_matrix'])

    # Modelleri diske kaydedelim!
    optimizer.save_portfolio_assets(stats['mean_returns'], stats['cov_matrix'], max_sharpe_res, min_vol_res)

    print("\n--- 🏆 MAKSİMUM SHARPE PORTFÖYÜ ---")
    print(f"Hisse Ağırlıkları: {max_sharpe_res['weights']}")
    print(f"Sharpe Oranı     : {max_sharpe_res['sharpe_ratio']}")