import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

class BankingCustomerDatasetGenerator:
    """
    Perakende bankacılık müşteri davranışlarını, RFM metriklerini ve
    Sağkalım Analizi için zaman boyutlu verileri simüle eden veri üreteci.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)

    def generate_customers(self, n_samples: int = 10000) -> pd.DataFrame:
        customer_ids = [f"CUST_{i+10000}" for i in range(n_samples)]
        age = np.random.randint(18, 75, size=n_samples)
        
        # Müşterinin bankadaki toplam süresi (1 - 120 ay arası)
        tenure_months = np.random.randint(1, 121, size=n_samples)
        
        balance = np.random.exponential(scale=35000, size=n_samples).clip(0, 250000)
        num_products = np.random.choice([1, 2, 3, 4], size=n_samples, p=[0.45, 0.35, 0.15, 0.05])
        has_credit_card = np.random.choice([0, 1], size=n_samples, p=[0.25, 0.75])
        is_active_member = np.random.choice([0, 1], size=n_samples, p=[0.48, 0.52])
        
        # RFM Davranışsal Özellikleri
        recency_days = np.random.exponential(scale=45, size=n_samples).clip(1, 365)
        frequency_year = np.random.poisson(lam=25, size=n_samples).clip(1, 150)
        monetary_value = (balance * 0.15 + np.random.exponential(scale=5000, size=n_samples)).clip(100, 100000)

        # 2. Risk Skoru ve Terk Etme (Churn) Olasılığı Mantığı
        churn_risk_score = (
            -1.2
            - 0.03 * (tenure_months / 12) # Bankada geçirdiği yıl arttıkça risk düşer
            - 0.4 * is_active_member # Aktif üyelerin riski düşer
            - 0.5 * (num_products == 2).astype(int) # 2 ürünü olanlar en sadıktır
            + 0.6 * (num_products == 1).astype(int) # Tek ürünü olanlar kolay terk eder
            + 0.008 * recency_days # Uzun süredir uğramayanların riski artar
            + 0.02 * (age > 50).astype(int)
        )

        churn_prob = 1 / (1 + np.exp(-churn_risk_score))
        churn = np.random.binomial(1, churn_prob)

        # Sağkalım Analizi Süresi (Terk edenlerin terk ettiği ay, etmeyenlerin mevcut süresi)
        duration_months = np.where(
            churn == 1, 
            np.random.randint(1, tenure_months + 1), 
            tenure_months
        )

        df = pd.DataFrame({
            'customer_id': customer_ids,
            'age': age,
            'tenure_months': tenure_months,
            'balance': np.round(balance, 2),
            'num_products': num_products,
            'has_credit_card': has_credit_card,
            'is_active_member': is_active_member,
            'recency_days': np.round(recency_days, 1),
            'frequency_year': frequency_year,
            'monetary_value': np.round(monetary_value, 2),
            'duration_months': duration_months,
            'churn': churn
        })

        return df

    def save_and_split(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        df.to_csv(os.path.join(data_dir, "raw_banking_customers.csv"), index=False)
        
        train_df, test_df = train_test_split(
            df, 
            test_size=0.2, 
            random_state=self.seed, 
            stratify=df['churn']
        )
        
        train_df.to_csv(os.path.join(data_dir, "train_banking_customers.csv"), index=False)
        test_df.to_csv(os.path.join(data_dir, "test_banking_customers.csv"), index=False)
        
        return train_df, test_df

if __name__ == "__main__":
    generator = BankingCustomerDatasetGenerator()
    data = generator.generate_customers()
    train, test = generator.save_and_split(data)
    
    churn_count = data['churn'].sum()
    churn_rate = data['churn'].mean() * 100
    
    print("\n--- MÜŞTERİ VERİ SETİ ÖZETİ ---")
    print(f"Toplam Müşteri Sayısı : {len(data)}")
    print(f"Sadık Müşteri (0)     : {len(data) - churn_count}")
    print(f"Terk Eden Müşteri (1) : {churn_count}")
    print(f"Terk (Churn) Oranı    : %{churn_rate:.2f}")