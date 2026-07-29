import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

class CreditDatasetGenerator:
    """
    Finansal mantık kurallarına uygun sentetik kredi risk veri seti üretir
    ve train/test olarak böler.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)

    def generate_data(self, n_samples: int = 10000) -> pd.DataFrame:
        # 1. Ham Özelliklerin Üretilmesi
        age = np.random.randint(21, 70, size=n_samples)
        income = np.random.normal(65000, 25000, size=n_samples).clip(15000, 250000)
        
        # Çalışma süresi yaşa bağlı olmalı
        emp_length = np.array([np.random.randint(0, min(15, a - 18)) for a in age])
        
        loan_amount = np.random.normal(15000, 8000, size=n_samples).clip(1000, 80000)
        debt_to_income = (np.random.beta(2, 5, size=n_samples) * 100).clip(5, 75)
        credit_history_length = np.array([np.random.randint(1, min(25, a - 18)) for a in age])
        
        # Geçmiş gecikme sayısı
        historical_defaults = np.random.choice([0, 1, 2, 3], size=n_samples, p=[0.85, 0.10, 0.04, 0.01])
        
        # Kredi kullanım amacı (Kategorik veri)
        loan_intent = np.random.choice(
            ['PERSONAL', 'EDUCATION', 'MEDICAL', 'VENTURE', 'HOMEIMPROVEMENT'],
            size=n_samples,
            p=[0.2, 0.25, 0.25, 0.15, 0.15]
        )

        df = pd.DataFrame({
            'age': age,
            'income': income,
            'emp_length': emp_length,
            'loan_amount': loan_amount,
            'debt_to_income': debt_to_income,
            'credit_history_length': credit_history_length,
            'historical_defaults': historical_defaults,
            'loan_intent': loan_intent
        })

        # 2. Risk Modelleme Log-Odds Formülü (Finansal Mantık Enjeksiyonu)
        # Gelir düştükçe, borç oranı arttıkça ve geçmiş gecikmeler fazla oldukça batma (default) ihtimali artar.
        log_odds = (
            -2.0
            + 0.05 * (df['loan_amount'] / df['income'] * 10)
            + 0.07 * df['debt_to_income']
            - 0.08 * df['emp_length']
            - 0.04 * df['credit_history_length']
            + 1.20 * df['historical_defaults']
        )
        
        # Log-odds değerini 0-1 arası Probability of Default (PD) değerine çeviriyoruz
        pd_probability = 1 / (1 + np.exp(-log_odds))
        
        # Olasılığa göre Bernoulli dağılımından 0 veya 1 default durumunu üretiyoruz
        df['default'] = np.random.binomial(1, pd_probability)
        
        # Yeni türetilmiş özellik (Feature Engineering)
        df['loan_to_income'] = df['loan_amount'] / df['income']

        return df

    def save_and_split(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        # Ham veriyi kaydet
        df.to_csv(os.path.join(data_dir, "raw_credit_data.csv"), index=False)
        
        # Train / Test bölmesi (%80 Eğitim, %20 Test)
        train_df, test_df = train_test_split(df, test_size=0.2, random_state=self.seed, stratify=df['default'])
        
        train_df.to_csv(os.path.join(data_dir, "train_credit_data.csv"), index=False)
        test_df.to_csv(os.path.join(data_dir, "test_credit_data.csv"), index=False)
        
        return train_df, test_df

if __name__ == "__main__":
    generator = CreditDatasetGenerator()
    data = generator.generate_data()
    train, test = generator.save_and_split(data)
    print(f"Veri üretildi ve bölündü! Toplam: {len(data)}, Train: {len(train)}, Test: {len(test)}")
    print(f"Default oranı: %{data['default'].mean() * 100:.2f}")