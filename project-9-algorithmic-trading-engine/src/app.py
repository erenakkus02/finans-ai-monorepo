import logging
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from hybrid_strategy import HybridTradingStrategy
from backtest_engine import BacktestEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AlgoTradingAPI")

app = FastAPI(
    title="Algoritmik Ticaret & Backtest Motoru API'si",
    description="Teknik İndikatörler (RSI, MACD) + FinBERT Haber Duygusu ile geçmiş borsa simülasyonu (Backtest) ve sinyal üretimi yapar.",
    version="1.0.0"
)

# --- Pydantic Şemaları ---

class BacktestRequest(BaseModel):
    initial_capital: float = Field(default=100000.0, gt=0.0, description="Başlangıç Sermayesi ($)", example=100000.0)
    commission_rate: float = Field(default=0.001, ge=0.0, le=0.05, description="Aracı Kurum Komisyon Oranı (%0.1 = 0.001)", example=0.001)
    rsi_buy_thresh: float = Field(default=45.0, ge=10.0, le=50.0, description="RSI Alım Eşiği", example=45.0)
    rsi_sell_thresh: float = Field(default=75.0, ge=50.0, le=90.0, description="RSI Satım Eşiği", example=75.0)
    csi_thresh: float = Field(default=0.15, ge=0.0, le=0.50, description="FinBERT Haber Hassasiyeti", example=0.15)

class BacktestResponse(BaseModel):
    initial_capital: float
    final_capital: float
    strategy_return_pct: float
    buy_hold_return_pct: float
    max_drawdown_pct: float
    total_trades_executed: int
    win_rate_pct: float
    profit_factor: float

# --- Veri Yükleme ---

try:
    logger.info("Borsa veri akışı yükleniyor...")
    train_df = pd.read_csv("data/train_market_feed.csv")
    logger.info("Backtest Motoru canlıya hazır.")
except Exception as e:
    logger.error(f"Veriler yüklenirken hata: {e}")
    raise e

@app.get("/health")
def health_check():
    return {"status": "healthy", "engine": "Hybrid Trading Strategy + BacktestEngine"}

@app.post("/run-backtest", response_model=BacktestResponse)
def run_backtest(request: BacktestRequest):
    try:
        # 1. Strateji Nesnesini Kur ve Sinyalleri Üret
        strategy = HybridTradingStrategy(
            rsi_buy_thresh=request.rsi_buy_thresh,
            rsi_sell_thresh=request.rsi_sell_thresh,
            csi_thresh=request.csi_thresh
        )
        df_signals = strategy.generate_signals(train_df)

        # 2. Backtest Simülasyonunu Çalıştır
        engine = BacktestEngine(
            initial_capital=request.initial_capital,
            commission_rate=request.commission_rate
        )
        results = engine.run_backtest(df_signals)

        return BacktestResponse(
            initial_capital=results["initial_capital"],
            final_capital=results["final_capital"],
            strategy_return_pct=results["strategy_return_pct"],
            buy_hold_return_pct=results["buy_hold_return_pct"],
            max_drawdown_pct=results["max_drawdown_pct"],
            total_trades_executed=results["total_trades_executed"],
            win_rate_pct=results["win_rate_pct"],
            profit_factor=results["profit_factor"]
        )

    except Exception as e:
        logger.error(f"Backtest çalıştırılırken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))