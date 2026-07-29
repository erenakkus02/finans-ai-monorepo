import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

class CustomerSegmentationEngine:
    """
    Müşterilere RFM Skorları atayan ve K-Means Kümeleme ile 
    bankacılık müşteri segmentlerini oluşturan modül.
    """
    def __init__(self, n_clusters: int = 4):
        self.n_clusters = n_clusters
        self.scaler = StandardScaler()
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        self.rfm_cols = ['recency_days', 'frequency_year', 'monetary_value']
        self.segment_map = {}

    def calculate_rfm_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        df_rfm = df.copy()
        
        # 1-5 arası çeyreklik (quintile) skorlaması yapıyoruz
        # Recency: Gün sayısı AZ olan daha iyidir (Terse çeviriyoruz: labels=[5,4,3,2,1])
        df_rfm['R_score'] = pd.qcut(df_rfm['recency_days'], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
        df_rfm['F_score'] = pd.qcut(df_rfm['frequency_year'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
        df_rfm['M_score'] = pd.qcut(df_rfm['monetary_value'], q=5, labels=[1, 2, 3, 4, 5]).astype(int)

        # Birleşik RFM Skoru (Örn: 555, 111)
        df_rfm['RFM_Score'] = (
            df_rfm['R_score'].astype(str) + 
            df_rfm['F_score'].astype(str) + 
            df_rfm['M_score'].astype(str)
        )
        return df_rfm

    def fit_predict_clusters(self, df: pd.DataFrame) -> pd.DataFrame:
        df_segmented = self.calculate_rfm_scores(df)
        
        # K-Means öncesi RFM özelliklerini StandardScaler ile ölçekleyelim
        X_rfm = df_segmented[self.rfm_cols]
        X_scaled = self.scaler.fit_transform(X_rfm)

        # K-Means Modelini eğit ve küme numaralarını (0, 1, 2, 3) atayalım
        cluster_labels = self.kmeans.fit_predict(X_scaled)
        df_segmented['cluster'] = cluster_labels

        # Silhouette Skorunu hesaplayalım
        sil_score = silhouette_score(X_scaled, cluster_labels)
        print(f"K-Means ({self.n_clusters} Küme) Silhouette Skoru: {sil_score:.4f}")

        # Kümeleri iş kurallarına göre adlandıralım (Segment Naming)
        # Her kümenin ortalama R, F, M değerlerine göre etiket üretiyoruz
        cluster_stats = df_segmented.groupby('cluster')[self.rfm_cols].mean()
        
        for cluster_id in range(self.n_clusters):
            rec = cluster_stats.loc[cluster_id, 'recency_days']
            freq = cluster_stats.loc[cluster_id, 'frequency_year']
            mon = cluster_stats.loc[cluster_id, 'monetary_value']

            if rec <= 30 and freq >= 25 and mon >= 20000:
                name = "CHAMPIONS (Şampiyonlar)"
            elif rec > 60 and (freq < 20 or mon < 10000):
                name = "AT_RISK (Risk Altındakiler)"
            elif rec > 90:
                name = "HIBERNATING (Uykudakiler)"
            else:
                name = "LOYAL (Sadık Müşteriler)"

            self.segment_map[cluster_id] = name

        df_segmented['segment_name'] = df_segmented['cluster'].map(self.segment_map)
        return df_segmented

if __name__ == "__main__":
    train_df = pd.read_csv("data/train_banking_customers.csv")
    engine = CustomerSegmentationEngine(n_clusters=4)
    result_df = engine.fit_predict_clusters(train_df)

    print("\n--- MÜŞTERİ SEGMENT DAĞILIMI ---")
    print(result_df['segment_name'].value_counts())
    
    print("\n--- SEGMENT BAZLI TERK (CHURN) ORANLARI ---")
    print(result_df.groupby('segment_name')['churn'].agg(
        total_customers='count',
        churned_customers='sum',
        churn_rate=lambda x: f"%{x.mean()*100:.2f}"
    ))