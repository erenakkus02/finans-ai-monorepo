import logging
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from portfolio_preprocessor import PortfolioPreprocessor
from markowitz_optimizer import MarkowitzOptimizer
from var_risk_engine import VaRRiskEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PortfolioOptimizationAPI")

app = FastAPI(
    title="Markowitz Portföy Optimizasyonu & VaR Risk Analitiği API'si",
    description="Markowitz Etkin Sınırı (MPT), Sharpe Oranı Optimizasyonu ve Value at Risk (VaR) motoru.",
    version="1.0.0"
)

# --- Pydantic Şemaları ---

class OptimizationRequest(BaseModel):
    capital_dollar: float = Field(..., gt=0.0, description="Yatırılacak Toplam Sermaye ($)", example=1000000.0)
    risk_free_rate: float = Field(default=0.05, ge=0.0, le=0.20, description="Risksiz Faiz Oranı (%5 = 0.05)", example=0.05)

class PortfolioStrategyDetail(BaseModel):
    weights_pct: dict = Field(..., description="Hisse senedi dağılım yüzdeleri (%)")
    allocated_dollar: dict = Field(..., description="Hisse senedi bazında yatırılacak tutarlar ($)")
    expected_annual_return_pct: float = Field(..., description="Beklenen Yıllık Getiri (%)")
    annual_volatility_pct: float = Field(..., description="Yıllık Risk / Volatilite (%)")
    sharpe_ratio: float = Field(..., description="Sharpe Oranı")

class OptimizationResponse(BaseModel):
    capital_dollar: float
    max_sharpe_portfolio: PortfolioStrategyDetail
    min_volatility_portfolio: PortfolioStrategyDetail
    var_95_confidence_dollar: float = Field(..., description="%95 Güvenle 1 Günlük Olası Maksimum Zarar (VaR)")
    cvar_95_confidence_dollar: float = Field(..., description="%95 Güvenle Kriz Anı Ortalama Zarar (CVaR)")

# --- Nesnelerin Yüklenmesi ---

try:
    logger.info("Portföy verileri ve optimizasyon motoru yükleniyor...")
    train_df = pd.read_csv("data/train_multi_asset_prices.csv", index_col="date")
    preprocessor = PortfolioPreprocessor()
    stats = preprocessor.process_prices(train_df)
    logger.info("Optimizasyon Motoru canlıya hazır.")
except Exception as e:
    logger.error(f"Veriler yüklenirken hata: {e}")
    raise e

@app.get("/health")
def health_check():
    return {"status": "healthy", "engine": "Markowitz MPT + scipy.optimize + VaRRiskEngine"}

@app.post("/optimize-portfolio", response_model=OptimizationResponse)
def optimize_portfolio(request: OptimizationRequest):
    try:
        optimizer = MarkowitzOptimizer(risk_free_rate=request.risk_free_rate)
        
        # 1. Optimizasyonlar
        max_sharpe_res = optimizer.optimize_max_sharpe(stats['mean_returns'], stats['cov_matrix'])
        min_vol_res = optimizer.optimize_min_volatility(stats['mean_returns'], stats['cov_matrix'])

        capital = request.capital_dollar

        # Dolar Dağılım Hesapları
        max_sharpe_alloc = {k: round(v * capital, 2) for k, v in max_sharpe_res["weights"].items()}
        min_vol_alloc = {k: round(v * capital, 2) for k, v in min_vol_res["weights"].items()}

        # 2. VaR Risk Hesabı (Max Sharpe Portföyü Ağırlıkları İçin)
        weights_arr = np.array(list(max_sharpe_res["weights"].values()))
        portfolio_daily_returns = stats['log_returns'].dot(weights_arr)
        
        risk_engine = VaRRiskEngine(portfolio_value=capital)
        var_info = risk_engine.calculate_var_cvar(portfolio_daily_returns, confidence_level=0.95)

        return OptimizationResponse(
            capital_dollar=capital,
            max_sharpe_portfolio=PortfolioStrategyDetail(
                weights_pct={k: round(v * 100, 2) for k, v in max_sharpe_res["weights"].items()},
                allocated_dollar=max_sharpe_alloc,
                expected_annual_return_pct=max_sharpe_res["expected_annual_return_pct"],
                annual_volatility_pct=max_sharpe_res["annual_volatility_pct"],
                sharpe_ratio=max_sharpe_res["sharpe_ratio"]
            ),
            min_volatility_portfolio=PortfolioStrategyDetail(
                weights_pct={k: round(v * 100, 2) for k, v in min_vol_res["weights"].items()},
                allocated_dollar=min_vol_alloc,
                expected_annual_return_pct=min_vol_res["expected_annual_return_pct"],
                annual_volatility_pct=min_vol_res["annual_volatility_pct"],
                sharpe_ratio=min_vol_res["sharpe_ratio"]
            ),
            var_95_confidence_dollar=var_info["historical_var_dollar"],
            cvar_95_confidence_dollar=var_info["historical_cvar_dollar"]
        )

    except Exception as e:
        logger.error(f"Portföy optimize edilirken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))