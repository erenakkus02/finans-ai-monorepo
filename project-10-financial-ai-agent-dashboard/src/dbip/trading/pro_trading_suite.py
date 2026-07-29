import logging
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DBIP_ProTradingSuite")

class ProTradingSuite:
    """
    Pozisyon Büyüklüğü (%1 Risk Kuralı), Canlı Alarm Motoru,
    Arbitraj Radarı ve Paper Trading Cüzdanını içeren Profesyonel Ticaret Paketi.
    """
    def __init__(self, initial_paper_balance: float = 100000.0):
        self.paper_balance = initial_paper_balance
        self.positions = {} # Open paper trading positions
        self.trade_history = []

    # --- 1. %1 RİSK KURALI & POZİSYON BÜYÜKLÜĞÜ HESAPLAYICI ---
    def calculate_position_size(self, capital: float, entry_price: float, stop_loss_price: float, max_risk_pct: float = 0.01) -> dict:
        """
        Sermayenin maksimum %1'ini riske atan ideal Lot adedi ve Stop-Loss seviyesi hesabı.
        """
        risk_amount_dollar = capital * max_risk_pct
        risk_per_unit = abs(entry_price - stop_loss_price)
        
        if risk_per_unit == 0:
            units = 0.0
        else:
            units = risk_amount_dollar / risk_per_unit

        total_position_value = units * entry_price

        return {
            "capital_dollar": capital,
            "max_risk_dollar": round(risk_amount_dollar, 2),
            "entry_price": entry_price,
            "stop_loss_price": stop_loss_price,
            "recommended_units": round(units, 4),
            "total_position_value_dollar": round(total_position_value, 2)
        }

    # --- 2. CANLI ALARM & UYARI MOTORU ---
    def check_trading_alerts(self, ticker: str, rsi_val: float, csi_val: float, price: float) -> list:
        """RSI ve FinBERT skorlarına göre canlı alarm ve uyarılar üretir."""
        alerts = []
        if rsi_val < 30 and csi_val > 0.15:
            alerts.append({
                "type": "STRONG_BUY_ALERT",
                "severity": "HIGH",
                "message": f"🔔 {ticker} için AŞIRI SATIM & OLUMLU HABER FIRSATI! (RSI: {rsi_val:.1f}, CSI: {csi_val:.2f})"
            })
        elif rsi_val > 75 and csi_val < -0.15:
            alerts.append({
                "type": "STRONG_SELL_ALERT",
                "severity": "HIGH",
                "message": f"⚠️ {ticker} için AŞIRI ALIM & OLUMSUZ HABER UYARISI! (RSI: {rsi_val:.1f}, CSI: {csi_val:.2f})"
            })
        return alerts

    # --- 3. İSTATİSTİKİ ARBİTRAJ & KORELASYON RADARI (PAIRS TRADING) ---
    def scan_pairs_arbitrage(self, price_series_a: pd.Series, price_series_b: pd.Series, ticker_a: str, ticker_b: str) -> dict:
        """İki varlık arasındaki fiyat makasını (Spread z-score) tarayarak arbitraj fırsatını yakalar."""
        ratio = price_series_a / price_series_b
        mean_ratio = ratio.mean()
        std_ratio = ratio.std()
        
        current_ratio = ratio.iloc[-1]
        z_score = (current_ratio - mean_ratio) / (std_ratio + 1e-8)

        opportunity = "NONE"
        if z_score > 2.0:
            opportunity = f"{ticker_a} PAHALI / {ticker_b} UCUZ -> {ticker_b} AL, {ticker_a} SAT"
        elif z_score < -2.0:
            opportunity = f"{ticker_a} UCUZ / {ticker_b} PAHALI -> {ticker_a} AL, {ticker_b} SAT"

        return {
            "pair": f"{ticker_a} / {ticker_b}",
            "z_score": round(float(z_score), 2),
            "arbitrage_opportunity": opportunity
        }

    # --- 4. CANLI PAPER TRADING CÜZDANI & PnL TAKİBİ ---
    def execute_paper_trade(self, ticker: str, action: str, units: float, price: float) -> dict:
        """Sıfır riskli sanal cüzdanda canlı Al/Sat emri yürütür."""
        cost = units * price
        
        if action == "BUY":
            if self.paper_balance < cost:
                return {"status": "FAILED", "reason": "Yetersiz Bakiye"}
            self.paper_balance -= cost
            self.positions[ticker] = self.positions.get(ticker, 0.0) + units
            trade_record = {"action": "BUY", "ticker": ticker, "units": units, "price": price, "cost": cost}
        elif action == "SELL":
            current_units = self.positions.get(ticker, 0.0)
            if current_units < units:
                return {"status": "FAILED", "reason": "Elinde Yeterli Adet Yok"}
            self.paper_balance += cost
            self.positions[ticker] -= units
            trade_record = {"action": "SELL", "ticker": ticker, "units": units, "price": price, "cost": cost}

        self.trade_history.append(trade_record)
        return {
            "status": "SUCCESS",
            "action": action,
            "ticker": ticker,
            "remaining_cash": round(self.paper_balance, 2),
            "open_positions": self.positions
        }

if __name__ == "__main__":
    suite = ProTradingSuite(initial_paper_balance=100000.0)
    
    # 1. %1 Risk Kuralı Testi
    risk_calc = suite.calculate_position_size(capital=100000.0, entry_price=150.0, stop_loss_price=142.50)
    print("\n--- 🛡️ %1 RİSK KURALI VE POZİSYON BÜYÜKLÜĞÜ ---")
    print(risk_calc)

    # 2. Canlı Alarm Testi
    alerts = suite.check_trading_alerts(ticker="NVDA", rsi_val=26.4, csi_val=0.35, price=920.0)
    print("\n--- 🔔 CANLI SİNYAL ALARMLARI ---")
    print(alerts)

    # 3. Paper Trading Cüzdan Testi
    trade_res = suite.execute_paper_trade(ticker="AAPL", action="BUY", units=100, price=180.0)
    print("\n--- 💰 SANAL CÜZDAN İŞLEM ÇIKTISI ---")
    print(trade_res)