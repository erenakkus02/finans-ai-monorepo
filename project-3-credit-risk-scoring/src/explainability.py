import joblib
import shap
import pandas as pd
import numpy as np

class CreditModelExplainer:
    """
    Trained LightGBM modelini alarak SHAP değerlerini hesaplar
    ve hem lokal hem de küresel bazda kararları açıklar.
    """
    def __init__(self, model_assets_path: str = "models/credit_risk_model_assets.joblib"):
        # Kaydettiğimiz model varlıklarını yüklüyoruz
        self.assets = joblib.load(model_assets_path)
        self.transformer = self.assets['transformer']
        self.model = self.assets['model']
        self.features = self.assets['features']
        
        # Ağaç tabanlı modeller için özel hızlı SHAP Explainer oluşturuyoruz
        self.explainer = shap.TreeExplainer(self.model)

    def explain_instance(self, raw_data: dict) -> dict:
        """
        Tek bir müşterinin ham verilerini alır, WoE dönüşümü yapar,
        SHAP değerlerini hesaplar ve risk katsayılarını döner.
        """
        # Ham veriyi DataFrame formatına getirelim
        df_raw = pd.DataFrame([raw_data])
        
        # Feature engineering: Gelir/Borç oranı ekleyelim
        df_raw['loan_to_income'] = df_raw['loan_amount'] / df_raw['income']
        
        # WoE Transformer ile veriyi modele uygun hale ezelim
        df_woe = self.transformer.transform(df_raw)[self.features]
        
        # Müşterinin nihai default (temerrüt) olasılığını hesapla
        pd_probability = float(self.model.predict_proba(df_woe)[0, 1])

        # SHAP değerlerini hesapla
        # output_names / raw tahmin çıktısı yerine log-odds/olasılık katkısını almak için
        # explainer'ı çağırıyoruz.
        shap_values = self.explainer.shap_values(df_woe)
        
        # binary classification için genellikle index 1 (default olma olasılığı) alınır
        if isinstance(shap_values, list):
            # Bazı LightGBM sürümlerinde shap_values liste olarak döner
            shap_val = shap_values[1][0]
        else:
            # Tekil matris dönerse
            shap_val = shap_values[0]
            if len(shap_val.shape) > 1:
                # İki sınıflı çıktının ikinci sınıfını (1) alıyoruz
                shap_val = shap_val[:, 1]

        # Her bir özelliğin katkısını sözlük yapısına çeviriyoruz
        contributions = {}
        for feature, val in zip(self.features, shap_val):
            contributions[feature] = float(val)

        # Modelin herhangi bir veri görmeden önceki temel (ortalama) risk puanı
        base_value = float(self.explainer.expected_value[1] if isinstance(self.explainer.expected_value, list) else self.explainer.expected_value)

        return {
            "probability_of_default": pd_probability,
            "base_risk_score": base_value,
            "contributions": contributions
        }

if __name__ == "__main__":
    # Test Edelim: Yüksek riskli ve Düşük riskli iki sahte başvuru oluşturalım
    explainer = CreditModelExplainer()
    
    # Müşteri A: Genç, geliri düşük, borcu çok yüksek, geçmişte 2 kez borcunu ödememiş (Yüksek Risk)
    applicant_a = {
        'age': 25,
        'income': 30000,
        'emp_length': 1,
        'loan_amount': 25000,
        'debt_to_income': 65.0,
        'credit_history_length': 2,
        'historical_defaults': 2,
        'loan_intent': 'MEDICAL'
    }
    
    # Müşteri B: Orta yaşlı, geliri yüksek, borcu az, geçmişte hiç gecikmesi yok (Düşük Risk)
    applicant_b = {
        'age': 45,
        'income': 150000,
        'emp_length': 10,
        'loan_amount': 20000,
        'debt_to_income': 10.0,
        'credit_history_length': 15,
        'historical_defaults': 0,
        'loan_intent': 'VENTURE'
    }
    
    result_a = explainer.explain_instance(applicant_a)
    result_b = explainer.explain_instance(applicant_b)
    
    print("\n--- MÜŞTERİ A (YÜKSEK RİSK) ANALİZİ ---")
    print(f"Temerrüt Olasılığı (PD): %{result_a['probability_of_default'] * 100:.2f}")
    print("Özellik Katkıları (Pozitifler riski artırır, negatifler azaltır):")
    for feat, contrib in sorted(result_a['contributions'].items(), key=lambda x: x[1], reverse=True):
        print(f" - {feat}: {contrib:+.4f}")
        
    print("\n--- MÜŞTERİ B (DÜŞÜK RİSK) ANALİZİ ---")
    print(f"Temerrüt Olasılığı (PD): %{result_b['probability_of_default'] * 100:.2f}")
    print("Özellik Katkıları:")
    for feat, contrib in sorted(result_b['contributions'].items(), key=lambda x: x[1], reverse=True):
        print(f" - {feat}: {contrib:+.4f}")