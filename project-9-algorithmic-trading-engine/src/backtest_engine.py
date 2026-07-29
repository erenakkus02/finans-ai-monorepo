import pandas as pd
import numpy as np
from hybrid_strategy import HybridTradingStrategy

class BacktestEngine:
    """
    Strateji sinyallerine göre 100.000$ sermaye, aracı kurum komisyonu (%0.1)
    ve portföy sermaye eğrisi (Equity Curve) ile Backtest simülasyonu yapan motor.
    """
    def __init__(self, initial_capital: float = 100000.0, commission_rate: float = 0.001):
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate

    def run_backtest(self, df_with_signals: pd.DataFrame) -> dict:
        capital = self.initial_capital
        position = 0.0 # Elimizdeki hisse adedi
        equity_curve = []
        trades = [] # İşlem kayıtları

        for i in range(len(df_with_signals)):
            price = df_with_signals['close'].iloc[i]
            signal = df_with_signals['signal'].iloc[i]
            date = df_with_signals['date'].iloc[i]

            # 🟢 AL SİNYALİ (BUY)
            if signal == 1 and position == 0:
                # Tüm sermaye ile hisse al (Komisyon düşülür)
                capital_after_comm = capital * (1 - self.commission_rate)
                position = capital_after_comm / price
                capital = 0.0
                trades.append({'type': 'BUY', 'date': date, 'price': price, 'capital': capital_after_comm})

            # 🔴 SAT SİNYALİ (SELL)
            elif signal == -1 and position > 0:
                # Elindeki tüm hisseleri sat (Komisyon düşülür)
                raw_capital = position * price
                capital = raw_capital * (1 - self.commission_rate)
                position = 0.0
                trades.append({'type': 'SELL', 'date': date, 'price': price, 'capital': capital})

            # Gün sonu toplam portföy değeri
            current_equity = capital + (position * price)
            equity_curve.append(current_equity)

        df_result = df_with_signals.copy()
        df_result['equity'] = equity_curve

        # --- METRİKLERİN HESAPLANMASI ---
        total_return_pct = ((equity_curve[-1] - self.initial_capital) / self.initial_capital) * 100.0
        
        # Buy & Hold (Al ve Yat) Karşılaştırma Metriği
        start_price = df_with_signals['close'].iloc[0]
        end_price = df_with_signals['close'].iloc[-1]
        buy_hold_return_pct = ((end_price - start_price) / start_price) * 100.0

        # Maximum Drawdown (MDD %) Hesabı
        equity_series = pd.Series(equity_curve)
        rolling_max = equity_series.cummax()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown_pct = abs(drawdown.min()) * 100.0

        # Trade İstatistikleri & Win Rate
        df_trades = pd.DataFrame(trades)
        win_rate_pct = 0.0
        profit_factor = 0.0
        
        if len(df_trades) >= 2:
            buy_trades = df_trades[df_trades['type'] == 'BUY']['capital'].values
            sell_trades = df_trades[df_trades['type'] == 'SELL']['capital'].values
            
            min_len = min(len(buy_trades), len(sell_trades))
            if min_len > 0:
                trade_returns = sell_trades[:min_len] - buy_trades[:min_len]
                wins = trade_returns[trade_returns > 0]
                losses = trade_returns[trade_returns < 0]
                
                win_rate_pct = (len(wins) / min_len) * 100.0
                gross_profit = wins.sum() if len(wins) > 0 else 1.0
                gross_loss = abs(losses.sum()) if len(losses) > 0 else 1.0
                profit_factor = gross_profit / gross_loss

        return {
            "initial_capital": self.initial_capital,
            "final_capital": round(equity_curve[-1], 2),
            "strategy_return_pct": round(total_return_pct, 2),
            "buy_hold_return_pct": round(buy_hold_return_pct, 2),
            "max_drawdown_pct": round(max_drawdown_pct, 2),
            "total_trades_executed": len(trades),
            "win_rate_pct": round(win_rate_pct, 2),
            "profit_factor": round(profit_factor, 2),
            "df_result": df_result
        }

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_market_feed.csv")
    strategy = HybridTradingStrategy()
    df_signals = strategy.generate_signals(train_df)

    engine = BacktestEngine(initial_capital=100000.0)
    results = engine.run_backtest(df_signals)

    print("\n--- 📈 BACKTEST SİMÜLASYON PERFORMANSI ---")
    print(f"Başlangıç Sermayesi : ${results['initial_capital']:,.2f}")
    print(f"Bitiş Sermayesi     : ${results['final_capital']:,.2f}")
    print(f"Strateji Getirisi   : %{results['strategy_return_pct']}")
    print(f"Al & Yat (Buy&Hold) : %{results['buy_hold_return_pct']}")
    print(f"Maksimum Düşüş (MDD): %{results['max_drawdown_pct']}")
    print(f"Toplam İşlem Sayısı : {results['total_trades_executed']}")
    print(f"Kazanma Oranı (Win) : %{results['win_rate_pct']}")
    print(f"Profit Factor       : {results['profit_factor']}")