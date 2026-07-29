import logging
import xml.etree.ElementTree as ET
import requests
import polars as pl
from datetime import datetime

logger = logging.getLogger("ForexExtractor")

class ForexExtractor:
    """
    Avrupa Merkez Bankası (ECB) XML feed'inden günlük döviz kurlarını çeken
    ve Polars kullanarak işleyen veri çekici sınıfı.
    """
    
    ECB_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"

    def fetch_xml_data(self) -> str:
        """
        ECB API'sine HTTP GET isteği gönderir ve XML içeriğini string olarak döner.
        """
        try:
            logger.info(f"ECB XML verisi çekiliyor: {self.ECB_URL}")
            response = requests.get(self.ECB_URL, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"ECB verisi çekilirken HTTP hatası oluştu: {e}")
            raise e

    def parse_xml_to_polars(self, xml_data: str) -> pl.DataFrame:
        """
        Gelen XML string'ini ayrıştırır, döviz kurlarını ayıklar ve 
        Polars DataFrame'ine dönüştürür.
        """
        logger.info("XML verisi Polars ile ayrıştırılıyor...")
        
        root = ET.fromstring(xml_data)
        
        date_str = None
        rates = []
        
        for elem in root.iter():
            if 'time' in elem.attrib:
                date_str = elem.attrib['time']
            if 'currency' in elem.attrib and 'rate' in elem.attrib:
                currency = elem.attrib['currency']
                rate = float(elem.attrib['rate'])
                rates.append((currency, rate))
                
        if not date_str:
            raise ValueError("XML dosyasında tarih bilgisi bulunamadı!")
            
        timestamp_val = datetime.strptime(date_str, "%Y-%m-%d")
        
        schema = {
            "timestamp": pl.Datetime,
            "base_currency": pl.String,
            "quote_currency": pl.String,
            "rate": pl.Float64
        }
        
        rows = []
        for curr, rate in rates:
            rows.append({
                "timestamp": timestamp_val,
                "base_currency": "EUR",
                "quote_currency": curr,
                "rate": rate
            })
            
        df = pl.DataFrame(rows, schema=schema)
        
        logger.info(f"Polars DataFrame başarıyla oluşturuldu. Satır sayısı: {len(df)}")
        return df

if __name__ == "__main__":
    # Test amaçlı kendi kendini çalıştırma bloğu
    logging.basicConfig(level=logging.INFO)
    extractor = ForexExtractor()
    xml_text = extractor.fetch_xml_data()
    df = extractor.parse_xml_to_polars(xml_text)
    print("\n--- POLARS ÇIKTISI (İLK 5 SATIR) ---")
    print(df.head(5))