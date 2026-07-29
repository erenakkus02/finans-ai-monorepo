import pytest
import polars as pl
from datetime import datetime
from src.forex_extractor import ForexExtractor
from src.sec_extractor import SECEdgarExtractor

# 1. MOCK (Sahte) ECB XML Verisi
MOCK_ECB_XML = """<?xml version="1.0" encoding="UTF-8"?>
<gesmes:Envelope xmlns:gesmes="http://www.gesmes.org/xml/2002-08-01" xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref">
    <gesmes:subject>Reference rates</gesmes:subject>
    <gesmes:Sender>
        <gesmes:name>European Central Bank</gesmes:name>
    </gesmes:Sender>
    <Cube>
        <Cube time="2026-07-17">
            <Cube currency="USD" rate="1.0920"/>
            <Cube currency="TRY" rate="33.1500"/>
        </Cube>
    </Cube>
</gesmes:Envelope>
"""

# 2. MOCK (Sahte) SEC JSON Verisi
MOCK_SEC_JSON = {
    "cik": "0000320193",
    "entityName": "Apple Inc.",
    "ticker": "AAPL",
    "filings": {
        "recent": {
            "accessionNumber": ["0000320193-26-000013", "0000320193-26-999999"],
            "filingDate": ["2026-05-01", "2026-05-02"],
            "reportDate": ["2026-03-28", "2026-03-29"],
            "form": ["10-Q", "8-K"], # 8-K bir finansal bilanço değildir, elenmesi gerekir!
            "primaryDocument": ["aapl-20260328.htm", "news_release.htm"]
        }
    }
}

def test_forex_extractor_parsing():
    """
    ForexExtractor'ın XML verisini doğru okuyup okumadığını ve 
    Polars DataFrame şemasının doğruluğunu test eder.
    """
    extractor = ForexExtractor()
    df = extractor.parse_xml_to_polars(MOCK_ECB_XML)
    
    # Çıktının Polars DataFrame olduğunu doğrula
    assert isinstance(df, pl.DataFrame)
    
    # 2 satır veri oluştuğunu doğrula (USD ve TRY)
    assert len(df) == 2
    
    # Kolon isimlerini ve veri tiplerini doğrula
    assert df.columns == ["timestamp", "base_currency", "quote_currency", "rate"]
    assert df["base_currency"][0] == "EUR"
    assert df["quote_currency"][0] == "USD"
    assert df["rate"][0] == 1.0920
    assert df["rate"][1] == 33.1500

def test_sec_extractor_parsing_and_filtering():
    """
    SECEdgarExtractor'ın sadece 10-K ve 10-Q raporlarını filtrelediğini,
    diğer formları (örn: 8-K) elediğini ve tarih tiplerini dönüştürdüğünü test eder.
    """
    extractor = SECEdgarExtractor()
    df = extractor.parse_submissions_to_polars(MOCK_SEC_JSON, "AAPL")
    
    assert isinstance(df, pl.DataFrame)
    
    # 8-K formu elenmeli, sadece 10-Q kalmalı (Satır sayısı 1 olmalı)
    assert len(df) == 1
    
    # Kolonların doğru geldiğini kontrol et
    assert "accessionNumber" in df.columns
    assert "ticker" in df.columns
    
    # Tarih tipine dönüşümün yapıldığını doğrula (Polars Date tipi olmalı)
    assert df["filingDate"].dtype == pl.Date
    assert df["filingDate"][0] == datetime.strptime("2026-05-01", "%Y-%m-%d").date()