import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

class TransactionDatasetGenerator:
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(self.seed)

    def generate_transactions(self, n_samples: int = 20000) -> pd.DataFrame:
        tx_amount = np.random.exponential(scale=60, size=n_samples).clip(2, 5000)
        avg_amount_30d = np.random.normal(50, 15, size=n_samples).clip(10, 300)
        tx_during_last_hour = np.random.poisson(lam=0.4, size=n_samples)
        distance_from_home_km = np.random.exponential(scale=15, size=n_samples).clip(0.1, 2000)
        time_since_last_tx_min = np.random.exponential(scale=120, size=n_samples).clip(1, 1440)
        
        tx_hour = np.random.randint(0, 24, size=n_samples)
        is_international = np.random.choice([0, 1], size=n_samples, p=[0.92, 0.08])

        amount_ratio = tx_amount / avg_amount_30d
        speed_kmh = (distance_from_home_km / (time_since_last_tx_min / 60)).clip(0, 2000)
        
        # Risk puanı formülünü daha belirgin yaptık
        fraud_risk_score = (
            -3.8
            + 1.5 * (amount_ratio > 4).astype(int)
            + 2.0 * (tx_during_last_hour >= 3).astype(int)
            + 2.5 * (speed_kmh > 400).astype(int)
            + 1.5 * ((tx_hour >= 1) & (tx_hour <= 4)).astype(int)
            + 1.2 * is_international
        )

        fraud_prob = 1 / (1 + np.exp(-fraud_risk_score))
        is_fraud = np.random.binomial(1, fraud_prob)

        df = pd.DataFrame({
            'tx_amount': np.round(tx_amount, 2),
            'avg_amount_30d': np.round(avg_amount_30d, 2),
            'amount_ratio': np.round(amount_ratio, 2),
            'tx_during_last_hour': tx_during_last_hour,
            'distance_from_home_km': np.round(distance_from_home_km, 2),
            'time_since_last_tx_min': np.round(time_since_last_tx_min, 2),
            'speed_kmh': np.round(speed_kmh, 2),
            'tx_hour': tx_hour,
            'is_international': is_international,
            'is_fraud': is_fraud
        })

        return df

    def save_and_split(self, df: pd.DataFrame, data_dir: str = "data") -> tuple:
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        df.to_csv(os.path.join(data_dir, "raw_transactions.csv"), index=False)
        train_df, test_df = train_test_split(df, test_size=0.2, random_state=self.seed, stratify=df['is_fraud'])
        
        train_df.to_csv(os.path.join(data_dir, "train_transactions.csv"), index=False)
        test_df.to_csv(os.path.join(data_dir, "test_transactions.csv"), index=False)
        
        return train_df, test_df

if __name__ == "__main__":
    generator = TransactionDatasetGenerator()
    data = generator.generate_transactions()
    train, test = generator.save_and_split(data)
    print(f"Yeni Veri Seti Üretildi! Toplam Fraud: {data['is_fraud'].sum()} (%{data['is_fraud'].mean()*100:.2f})")