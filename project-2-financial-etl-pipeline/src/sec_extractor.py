import logging
import requests
import polars as pl
from datetime import datetime

logger = logging.getLogger("SECEdgarExtractor")

class SECEdgarExtractor:
    """
    SEC EDGAR API'sinden şirketlerin 10-K ve 10-Q rapor bildirim
    metadata verilerini çeken ve Polars ile işleyen veri çekici sınıfı.
    """

    # SEC'in talep ettiği kurumsal kimlik bilgisi (Kendi bilgilerinle değiştirebilirsin)
    USER_AGENT = "QuantAcademy (contact@quantacademy.com)"
    
    # Şirketlerin SEC veritabanındaki 10 haneli benzersiz CIK kodları
    # (Apple ve Microsoft örnek olarak alınmıştır, başındaki sıfırlar zorunludur)
    CIK_MAP = {
        "AAPL": "0000320193",
        "MSFT": "0000789019"
    }

    def fetch_company_submissions(self, ticker: str) -> dict:
        """
        Verilen ticker'ın CIK koduna göre SEC EDGAR JSON API'sinden 
        tüm bildirim geçmişini çeker.
        """
        if ticker not in self.CIK_MAP:
            raise ValueError(f"Ticker {ticker} için CIK kodu bulunamadı! CIK_MAP'i güncelleyin.")

        cik = self.CIK_MAP[ticker]
        url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        
        # SEC kurallarına uygun Header tanımı
        headers = {
            "User-Agent": self.USER_AGENT,
            "Accept-Encoding": "gzip, deflate"
        }

        try:
            logger.info(f"{ticker} (CIK: {cik}) için SEC başvuruları çekiliyor...")
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"SEC submissions çekilirken hata oluştu: {e}")
            raise e

    def parse_submissions_to_polars(self, data: dict, ticker: str) -> pl.DataFrame:
        """
        SEC'ten gelen JSON verisini Polars ile ayrıştırır, 
        sadece 10-K ve 10-Q bildirimlerini filtreler.
        """
        logger.info(f"{ticker} için JSON verisi Polars ile işleniyor...")
        
        # SEC JSON yapısında tüm son bildirimler 'filings' -> 'recent' altında bir dict olarak tutulur
        recent_filings = data.get("filings", {}).get("recent", {})
        
        if not recent_filings:
            raise ValueError("JSON verisinde recent filings yapısı bulunamadı!")

        # 1. Ham veriyi Polars DataFrame'e çeviriyoruz
        df = pl.DataFrame(recent_filings)

        # 2. Sadece 10-K ve 10-Q form tiplerini filtreliyoruz
        df_filtered = df.filter(pl.col("form").is_in(["10-K", "10-Q"]))

        # 3. İhtiyacımız olan kolonları seçiyoruz
        df_selected = df_filtered.select([
            "accessionNumber",
            "filingDate",
            "reportDate",
            "form",
            "primaryDocument"
        ])

        # 4. Kolon ekleme ve Veri Tipi Dönüşümleri (with_columns)
        df_final = df_selected.with_columns([
            pl.lit(ticker).alias("ticker"),
            pl.lit(self.CIK_MAP[ticker]).alias("cik"),
            pl.col("filingDate").str.to_date("%Y-%m-%d"),
            pl.col("reportDate").str.to_date("%Y-%m-%d")
        ])

        logger.info(f"{ticker} için işlem tamamlandı. Rapor sayısı: {len(df_final)}")
        return df_final

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    extractor = SECEdgarExtractor()
    
    # Apple (AAPL) verilerini çekip test ediyoruz
    json_data = extractor.fetch_company_submissions("AAPL")
    df = extractor.parse_submissions_to_polars(json_data, "AAPL")
    
    print("\n--- SEC EDGAR POLARS ÇIKTISI (İLK 5 SATIR) ---")
    print(df.head(5))