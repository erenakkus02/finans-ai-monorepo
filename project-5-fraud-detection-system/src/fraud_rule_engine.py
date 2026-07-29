import joblib
import pandas as pd

class FraudRuleEngine:
    """
    Sert İş Kuralları (Hard Rules) + XGBoost ML Olasılığı + Isolation Forest Anomali
    skorlarını birleştirerek nihai kararı veren Hibrit Fraud Motoru.
    """
    def __init__(self, model_assets_path: str = "models/fraud_model_assets.joblib"):
        self.assets = joblib.load(model_assets_path)
        self.preprocessor = self.assets["preprocessor"]
        self.xgb_model = self.assets["xgb_model"]
        self.iso_forest = self.assets["iso_forest"]
        self.optimal_threshold = self.assets["optimal_threshold"]
        self.features = self.assets["features"]

    def evaluate_transaction(self, raw_tx: dict) -> dict:
        df_raw = pd.DataFrame([raw_tx])
        
        # Sert Kurallar (Hard Rules) Kontrolü
        speed_kmh = raw_tx.get("speed_kmh", 0)
        amount_ratio = raw_tx.get("amount_ratio", 1.0)
        is_international = raw_tx.get("is_international", 0)
        tx_hour = raw_tx.get("tx_hour", 12)

        # SERT KURAL 1: Fiziksel imkansızlık (Hız > 500 km/h) -> Anında RED
        if speed_kmh > 500:
            return {
                "verdict": "DECLINE",
                "risk_level": "EXTREME",
                "fraud_probability": 0.99,
                "is_anomaly": True,
                "optimal_threshold_used": round(self.optimal_threshold, 4),
                "reason": "Hard Rule Violation: Fiziksel olarak imkansız işlem hızı (Mesafe/Zaman Hatalı)."
            }

        # SERT KURAL 2: Gece saatlerinde yurt dışı yüksek tutarlı harcama -> İncelemeye Al
        if (tx_hour >= 1 and tx_hour <= 4) and is_international == 1 and amount_ratio > 3.0:
            return {
                "verdict": "FLAG_FOR_REVIEW",
                "risk_level": "HIGH",
                "fraud_probability": 0.85,
                "is_anomaly": True,
                "optimal_threshold_used": round(self.optimal_threshold, 4),
                "reason": "Hard Rule Violation: Gece saatinde yüksek tutarlı uluslararası işlem."
            }

        # Canlı Tahmin için transform_inference kullanıyoruz
        X_scaled = self.preprocessor.transform_inference(df_raw)
        X_scaled_feat = X_scaled[self.features]

        # ML Olasılığı ve Anomali Skoru
        fraud_prob = float(self.xgb_model.predict_proba(X_scaled_feat)[0, 1])
        anomaly_score = int(self.iso_forest.predict(X_scaled_feat)[0]) # -1: Anomali, 1: Normal

        if fraud_prob >= self.optimal_threshold or anomaly_score == -1:
            if fraud_prob >= 0.50:
                verdict = "DECLINE"
                risk_level = "HIGH"
            else:
                verdict = "FLAG_FOR_REVIEW"
                risk_level = "MEDIUM"
        else:
            verdict = "APPROVE"
            risk_level = "LOW"

        return {
            "verdict": verdict,
            "risk_level": risk_level,
            "fraud_probability": round(fraud_prob, 4),
            "is_anomaly": True if anomaly_score == -1 else False,
            "optimal_threshold_used": round(self.optimal_threshold, 4),
            "reason": "ML Model & Anomaly Engine Evaluation"
        }

if __name__ == "__main__":
    engine = FraudRuleEngine()