import joblib
import numpy as np
import pandas as pd

class CLTVCalculator:
    """
    Kaplan-Meier sağkalım olasılıklarını ve müşteri bakiye marjını birleştirerek
    bireysel Müşteri Yaşam Boyu Değerini (CLTV) hesaplayan sınıf.
    """
    def __init__(self, model_assets_path: str = "models/survival_churn_assets.joblib", discount_rate: float = 0.10):
        self.assets = joblib.load(model_assets_path)
        self.kmf = self.assets["kmf"]
        self.discount_rate = discount_rate # Yıllık %10 İskonto / İflas Riski Oranı

    def calculate_individual_cltv(self, customer_row: dict, months_ahead: int = 36) -> dict:
        """
        Gelecek N ay (Örn: 36 ay) boyunca müşterinin bankaya bırakacağı net bugünkü değeri (CLTV) hesaplar.
        """
        balance = customer_row.get("balance", 0.0)
        num_products = customer_row.get("num_products", 1)
        is_active = customer_row.get("is_active_member", 0)
        
        # Müşterinin aylık ortalama kâr marjı (Bakiye nema marjı + ürün işlem ücretleri)
        monthly_margin = (balance * 0.002) + (num_products * 15.0) + (is_active * 25.0)

        cltv_total = 0.0
        survival_timeline = {}

        for month in range(1, months_ahead + 1):
            # Kaplan-Meier modelinden o aydaki sağkalım olasılığını (S(t)) alıyoruz
            s_t = float(self.kmf.predict(month))
            
            # Paranın zaman değeri (NBD - Net Bugünkü Değer İskontosu)
            discount_factor = (1 + (self.discount_rate / 12)) ** month
            
            # Beklenen Aylık Nakit Akışı = (Aylık Kâr * Kalma Olasılığı) / İskonto
            expected_cash_flow = (monthly_margin * s_t) / discount_factor
            cltv_total += expected_cash_flow
            
            if month in [6, 12, 24, 36]:
                survival_timeline[f"month_{month}_survival_prob"] = round(s_t, 4)

        return {
            "customer_id": customer_row.get("customer_id", "UNKNOWN"),
            "estimated_monthly_margin": round(monthly_margin, 2),
            "cltv_36_months": round(cltv_total, 2),
            "survival_timeline": survival_timeline
        }

if __name__ == "__main__":
    calculator = CLTVCalculator()
    
    # Müşteri A: Yüksek Bakiyeli, Aktif, 3 Ürünlü (Şampiyon Müşteri)
    cust_a = {
        'customer_id': 'CUST_CHAMPION_01',
        'balance': 120000.0,
        'num_products': 3,
        'is_active_member': 1
    }
    
    # Müşteri B: Düşük Bakiyeli, Pasif, 1 Ürünlü (Riskli Müşteri)
    cust_b = {
        'customer_id': 'CUST_RISKY_02',
        'balance': 1500.0,
        'num_products': 1,
        'is_active_member': 0
    }

    res_a = calculator.calculate_individual_cltv(cust_a)
    res_b = calculator.calculate_individual_cltv(cust_b)

    print("\n--- MÜŞTERİ A (ŞAMPİYON) CLTV DEĞERİ ---")
    print(f"Aylık Kâr Marjı  : ${res_a['estimated_monthly_margin']}")
    print(f"3 Yıllık CLTV    : ${res_a['cltv_36_months']}")
    print(f"Sağkalım Eğrisi  : {res_a['survival_timeline']}")

    print("\n--- MÜŞTERİ B (RİSKLİ) CLTV DEĞERİ ---")
    print(f"Aylık Kâr Marjı  : ${res_b['estimated_monthly_margin']}")
    print(f"3 Yıllık CLTV    : ${res_b['cltv_36_months']}")
    print(f"Sağkalım Eğrisi  : {res_b['survival_timeline']}")