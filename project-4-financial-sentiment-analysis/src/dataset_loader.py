import os
import pandas as pd

class FinancialDatasetLoader:
    """
    Finansal haber başlıkları, bilançolar ve kap açıklamalarından oluşan 
    test veri setini oluşturan ve yükleyen sınıf.
    """
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.file_path = os.path.join(self.data_dir, "financial_news_benchmark.csv")

    def create_benchmark_dataset(self) -> pd.DataFrame:
        """
        Gerçekçi finansal haberler ve bunların beklenen duygu (sentiment) etiketlerini üretir.
        """
        benchmark_data = [
            # Positive (Olumlu) Haberler
            {
                "ticker": "AAPL",
                "headline": "Apple reports record-breaking quarterly revenue driven by strong iPhone sales and services growth.",
                "true_sentiment": "positive",
                "category": "Earnings"
            },
            {
                "ticker": "NVDA",
                "headline": "Nvidia launches new AI microchips, exceeding Wall Street revenue forecasts by 25 percent.",
                "true_sentiment": "positive",
                "category": "Product Launch"
            },
            {
                "ticker": "MSFT",
                "headline": "Microsoft cloud division Azure secures multi-billion dollar enterprise contract.",
                "true_sentiment": "positive",
                "category": "Contract"
            },
            
            # Negative (Olumsuz) Haberler
            {
                "ticker": "TSLA",
                "headline": "Tesla recalls 500,000 vehicles due to steering mechanism defect, triggering stock decline.",
                "true_sentiment": "negative",
                "category": "Recall"
            },
            {
                "ticker": "AAPL",
                "headline": "Regulators initiate antitrust investigation against Apple app store fees and monopolistic practices.",
                "true_sentiment": "negative",
                "category": "Regulation"
            },
            {
                "ticker": "AMZN",
                "headline": "Amazon reports unexpected operating loss as supply chain costs soar sharply.",
                "true_sentiment": "negative",
                "category": "Earnings"
            },
            
            # Neutral (Nötr / Etkisiz) Haberler
            {
                "ticker": "MSFT",
                "headline": "Microsoft schedules annual shareholder meeting for November 15 to vote on routine board positions.",
                "true_sentiment": "neutral",
                "category": "Corporate Governance"
            },
            {
                "ticker": "NVDA",
                "headline": "Nvidia CEO to deliver keynote speech at the upcoming tech conference in San Francisco.",
                "true_sentiment": "neutral",
                "category": "Events"
            }
        ]
        return pd.DataFrame(benchmark_data)

    def load_or_create(self) -> pd.DataFrame:
        """
        Veri seti varsa diskten yükler, yoksa sıfırdan oluşturup kaydeder.
        """
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        if not os.path.exists(self.file_path):
            df = self.create_benchmark_dataset()
            df.to_csv(self.file_path, index=False)
            print(f"Benchmark veri seti oluşturuldu ve kaydedildi: {self.file_path}")
        else:
            df = pd.read_csv(self.file_path)
            print(f"Benchmark veri seti yüklendi: {self.file_path}")
            
        return df

    def get_headlines_by_ticker(self, ticker: str) -> list:
        """
        Belirli bir şirkete (örneğin AAPL) ait tüm haber başlıklarını filtreler.
        """
        df = self.load_or_create()
        filtered = df[df['ticker'] == ticker.upper()]
        return filtered['headline'].tolist()

if __name__ == "__main__":
    loader = FinancialDatasetLoader()
    df = loader.load_or_create()
    print("\n--- ÖRNEK VERİ SETİ ---")
    print(df[['ticker', 'headline', 'true_sentiment']].head(5))
    print(f"\nToplam Haber Sayısı: {len(df)}")