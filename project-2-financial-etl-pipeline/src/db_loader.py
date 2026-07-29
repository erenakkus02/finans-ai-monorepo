import logging
import polars as pl
from db_connector import DBConnector

logger = logging.getLogger("DBLoader")

class DBLoader:
    """
    Polars DataFrame'lerini PostgreSQL veritabanına toplu (bulk)
    olarak yazmaktan sorumlu sınıf.
    """

    def __init__(self, db_connector: DBConnector):
        self.db = db_connector

    def load_forex_rates(self, df: pl.DataFrame) -> None:
        """
        Polars döviz kurları tablosunu fact_forex_rates tablosuna yazar.
        """
        logger.info("Döviz kurları veritabanına yükleniyor...")
        
        # Kolon sıralamasını garantiye almak için select ile sıralıyoruz
        # .rows() metodu DataFrame'i Python tuple listesine dönüştürür (Toplu yazma için gereklidir)
        records = df.select(["timestamp", "base_currency", "quote_currency", "rate"]).rows()

        insert_query = """
            INSERT INTO fact_forex_rates (timestamp, base_currency, quote_currency, rate)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (base_currency, quote_currency, timestamp) DO UPDATE SET
                rate = EXCLUDED.rate;
        """
        self.db.execute_batch(insert_query, records)
        logger.info(f"{len(records)} adet döviz kuru kaydı başarıyla yazıldı.")

    def load_sec_filings(self, df: pl.DataFrame) -> None:
        """
        Polars SEC bildirimleri tablosunu fact_sec_filings tablosuna yazar.
        """
        logger.info("SEC bildirimleri veritabanına yükleniyor...")
        
        records = df.select([
            "accessionNumber", "ticker", "cik", "form", 
            "filingDate", "reportDate", "primaryDocument"
        ]).rows()

        insert_query = """
            INSERT INTO fact_sec_filings (accession_number, ticker, cik, form, filing_date, report_date, primary_document)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (accession_number) DO NOTHING;
        """
        self.db.execute_batch(insert_query, records)
        logger.info(f"{len(records)} adet SEC bildirim kaydı başarıyla yazıldı.")   