import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import logging
from dbip.data.feature_store import DBIPFeatureStore
from dbip.models.unified_engine import UnifiedFinancialAIEngine
from dbip.trading.pro_trading_suite import ProTradingSuite

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DBIP_AIAgentRouter")

class FinancialAIAgentRouter:
    """
    Doğal dildeki kullanıcı isteklerini (Natural Language Prompts) ve dinamik sembolleri
    ayrıştırıp arka plandaki doğru Yapay Zeka motorunu tetikleyen Otonom Ajan.
    """
    def __init__(self):
        self.feature_store = DBIPFeatureStore()
        self.ai_engine = UnifiedFinancialAIEngine()
        self.trading_suite = ProTradingSuite()

    def process_query(self, user_query: str) -> dict:
        """Kullanıcı sorusunu niyetine ve dinamik varlık sembolüne göre doğru araca yönlendirir."""
        query_lower = user_query.lower()
        logger.info(f"AI Agent Istek Isliyor: '{user_query}'")

        # Dynamic Ticker Detection
        extracted_ticker = "BTC-USD"
        ticker_map = {
            "bitcoin": "BTC-USD", "btc": "BTC-USD", "ethereum": "ETH-USD", "eth": "ETH-USD",
            "solana": "SOL-USD", "sol": "SOL-USD", "nvidia": "NVDA", "nvda": "NVDA",
            "apple": "AAPL", "aapl": "AAPL", "microsoft": "MSFT", "msft": "MSFT",
            "thy": "THYAO.IS", "thyao": "THYAO.IS", "eregli": "EREGL.IS", "eregl": "EREGL.IS",
            "tupras": "TUPRS.IS", "altin": "GC=F", "gold": "GC=F"
        }
        for word, sym in ticker_map.items():
            if word in query_lower:
                extracted_ticker = sym
                break

        # 1. NİYET: Kredi Riski Sorgusu
        if any(w in query_lower for w in ['kredi', 'risk', 'debt', 'dti', 'skor', 'ahmet']):
            sql_cust = self.feature_store.get_customer_from_sql(101)
            res = self.ai_engine.predict_credit_risk(
                debt_to_income=sql_cust.get('debt_to_income', 0.35),
                credit_score=sql_cust.get('credit_score', 720),
                income=sql_cust.get('income_annual', 85000.0)
            )
            summary = f"AI Yaniti: Docker PostgreSQL Musteri #{sql_cust['customer_id']} Kredi Skoru {res['credit_score']} ({res['risk_tier']}). Temerrut Olasiligi: %{res['pd_percentage']}. Karar: {res['decision']}."
            return {"intent": "CREDIT_RISK", "answer": summary, "data": res}

        # 2. NİYET: Churn & Yaşam Boyu Değer Sorgusu
        elif any(w in query_lower for w in ['churn', 'kayıp', 'terk', 'cltv', 'yaşam boyu']):
            res = self.ai_engine.predict_customer_churn(tenure_months=24, monthly_charges=120.0, total_transactions=45)
            summary = f"AI Yaniti: Musteri Terk Olasiligi %{res['churn_probability_pct']}. Tahmini CLTV Degeri: ${res['estimated_cltv_dollar']}. Risk Seviyesi: {res['risk_level']}."
            return {"intent": "CUSTOMER_CHURN", "answer": summary, "data": res}

        # 3. NİYET: Fiyat Tahmini Sorgusu (PyTorch LSTM)
        elif any(w in query_lower for w in ['fiyat', 'tahmin', 'forecast', 'yarın', 'hedef', 'analiz']):
            df_feed = self.feature_store.fetch_live_market_feed(extracted_ticker, period="1mo")
            curr_p = df_feed['close'].iloc[-1] if not df_feed.empty else 100.0
            history_p = df_feed['close'].tolist() if not df_feed.empty else [100.0]*30
            
            res = self.ai_engine.predict_future_price(current_price=curr_p, history_prices=history_p)
            clean_trend = str(res['trend']).replace('🟢','').replace('🔴','')
            summary = f"AI Yaniti ({extracted_ticker}): Mevcut Fiyat ${curr_p:,.2f}. PyTorch LSTM 31. Gun Hedef Fiyat: ${res['target_31st_day_price']:,.2f} (%{res['expected_return_pct']} Beklenen Getiri, Trend: {clean_trend})."
            return {"intent": "PRICE_FORECAST", "answer": summary, "data": res}

        # 4. NİYET: Algo Trading Backtest Sorgusu
        elif any(w in query_lower for w in ['backtest', 'strateji', 'sma', 'rsi', 'test']):
            res = self.ai_engine.backtest_strategy([100.0 + i*0.8 for i in range(50)])
            summary = f"AI Yaniti: SMA/RSI Algo Strateji Backtest Sonucu: Toplam Getiri %{res['total_return_pct']}. Win-Rate: %{res['win_rate_pct']}. Toplam Islem: {res['total_trades']}."
            return {"intent": "ALGO_BACKTEST", "answer": summary, "data": res}

        # 5. NİYET: Portföy Optimizasyonu Sorgusu (Markowitz)
        elif any(w in query_lower for w in ['portföy', 'portfolio', 'dağılım', 'var', 'sharpe', 'sermaye']):
            res = self.ai_engine.optimize_portfolio(tickers=['BTC-USD', 'ETH-USD', 'NVDA', 'AAPL', 'THYAO.IS'], capital_dollar=1000000.0)
            summary = f"AI Yaniti: 1 Milyon $ Portfoy icin Max Sharpe Orani {res['sharpe_ratio']}. Beklenen Getiri: %{res['expected_annual_return_pct']}. %95 VaR Zarar Siniri: ${res['var_95_confidence_dollar']:,.2f}."
            return {"intent": "PORTFOLIO_OPTIMIZATION", "answer": summary, "data": res}

        # 6. NİYET: Fraud / Sahte İşlem Sorgusu
        elif any(w in query_lower for w in ['fraud', 'dolandırıcı', 'sahte', 'şüpheli']):
            res = self.ai_engine.predict_fraud(amount=8500.0, speed_kmh=550)
            summary = f"AI Yaniti: Dolandiricilik Olasiligi %{res['fraud_probability_pct']}. Karar: {res['decision']}."
            return {"intent": "FRAUD_DETECTION", "answer": summary, "data": res}

        # Varsayılan Genel Yanıt
        else:
            res = self.ai_engine.analyze_news_sentiment(user_query)
            clean_sentiment = str(res['sentiment']).replace('🟢','').replace('🔴','').replace('⚪','')
            summary = f"AI Yaniti: Piyasa Duygusu {clean_sentiment} (CSI: {res['composite_sentiment_index']}). Sinyal: {res['recommendation_signal']}."
            return {"intent": "GENERAL_SENTIMENT", "answer": summary, "data": res}