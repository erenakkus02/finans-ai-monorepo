# 📝 Proje 2 Kapsamlı Başucu Kitabı (Cheatsheet): Orkestre Finansal ETL Boru Hattı

Bu belge, Proje 2 kapsamında geliştirdiğimiz Docker çoklu-konteyner mimarisini, Apache Airflow DAG tasarımlarını, Polars yüksek performanslı veri işleme fonksiyonlarını ve unit test (mocking) pratiklerini içeren Türkçe başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`docker-compose.yml`** | Proje Kökü | TimescaleDB ve Airflow konteynerlerini aynı sanal ağda başlatır. | Çoklu servislerin bağımlılıklarını (`depends_on`) ve port yönlendirmelerini tek komutla yönetir. |
| **`requirements.txt`** | Proje Kökü | Python kütüphane bağımlılıklarını listeler. | Sanal ortamların (`.venv`) taşınabilir olmasını sağlar. |
| **`.env`** | Proje Kökü | Lokal terminalden Docker veritabanına erişim için bağlantı bilgilerini tutar. | Bilgisayarımızın Docker'daki `5433` portuna erişmesini sağlar. |
| **`dags/financial_dag.py`** | `dags/` | Airflow DAG akış şemasını ve görevleri (`PythonOperator`) tanımlar. | İş zamanlaması, hata durumunda tekrar deneme (`retries`) ve paralelleştirmeyi yönetir. |
| **`src/forex_extractor.py`** | `src/` | ECB XML feed'inden kurları çekip Polars ile işleyen sınıftır. | Namespace bağımsız XML okuma ve veri tipi eşlemeyi gösterir. |
| **`src/sec_extractor.py`** | `src/` | SEC EDGAR JSON API'sinden 10-K/10-Q raporlarını çeken sınıftır. | SEC User-Agent kuralına uyum ve veri süzme (filtering) işlemlerini yapar. |
| **`src/db_connector.py`** | `src/` | Konteyner içi ve dışı veritabanı bağlantı yönetimidir. | SQL enjeksiyon korumalı transaction yönetimini sağlar. |
| **`src/db_loader.py`** | `src/` | Polars DataFrame verilerini SQL'e toplu yazan (`execute_batch`) sınıftır. | Polars verilerini veritabanı şemasına uygun tuple listelerine dönüştürür. |
| **`tests/test_extractors.py`** | `tests/` | Extractor sınıflarını internete çıkmadan mock verilerle denetleyen unit testtir. | API çökmelerinden etkilenmeyen kararlı (stable) test suitidir. |

---

## ⚙️ 2. Docker & Çoklu Konteyner Haberleşmesi

### A. Docker İç Network İletişimi (Konteynerlerin Konuşması)
* **`DB_HOST=timescaledb`:** Airflow konteyneri, veritabanına bağlanırken doğrudan `localhost` kullanamaz. Docker Compose ağında, servis ismi olan `timescaledb` otomatik olarak veritabanı konteynerinin IP adresine çözümlenir (DNS resolution).
* **Port Yönetimi:** Konteynerler kendi iç ağlarında varsayılan port olan `5432` üzerinden konuşurlar. Ancak bizim lokal bilgisayarımızdaki veritabanı (5423) ile çakışmaması için dış dünyaya `"5433:5432"` (Host Portu : Container Portu) şeklinde açtık.

### B. Konteyner Başlangıcında Dinamik Paket Kurulumu
```yaml
environment:
  - _PIP_ADDITIONAL_REQUIREMENTS=polars pyarrow psycopg2-binary requests python-dotenv
```
* **İşlevi:** Resmi Airflow imajının bu çevre değişkeni, konteyner her başladığında listelenen Python paketlerini otomatik olarak konteynerin içine kurar. Geliştirme ortamında özel bir Dockerfile yazma maliyetini ortadan kaldırır.

---

## 🧬 3. Polars & XML Veri Dönüştürme Hile Sayfası (Cheat Sheet)

### A. Namespace Bağımsız XML Okuma
XML içerisindeki karmaşık ad alanlarını (namespaces) bypass ederek veri okumak için:
```python
import xml.etree.ElementTree as ET

root = ET.fromstring(xml_text)
for elem in root.iter():
    if 'currency' in elem.attrib and 'rate' in elem.attrib:
        rates.append((elem.attrib['currency'], float(elem.attrib['rate'])))
```

### B. Polars DataFrame Şeması ve Tip Dönüşümü
Polars'ta veri tipi uyuşmazlığı yaşamamak için şemayı açıkça tanımlayıp String tarihleri Date tipine çevirmek:
```python
schema = {
    "timestamp": pl.Datetime,
    "base_currency": pl.String,
    "quote_currency": pl.String,
    "rate": pl.Float64
}
df = pl.DataFrame(rows, schema=schema)

# String Tarihi Date Nesnesine Çevirme
df_final = df.with_columns([
    pl.col("filingDate").str.to_date("%Y-%m-%d")
])
```

### C. Polars verilerini SQL `execute_batch` Formatına Dönüştürme
Polars DataFrame'deki verileri veritabanına yazılacak sıraya göre seçip listeye dönüştürmek:
```python
records = df.select(["timestamp", "base_currency", "quote_currency", "rate"]).rows()
# Sonuç: [(datetime(2026, 7, 17), 'EUR', 'USD', 1.092), ...]
```

---

## ⏰ 4. Apache Airflow DAG Yapılandırma Standartları

* **`catchup=False`:** DAG aktif edildiğinde başlangıç tarihinden (`start_date`) bugüne kadar olan geçmiş günlerin tümü için iş akışının otomatik tetiklenmesini engeller.
* **`PythonOperator`:** Python fonksiyonlarını birer Airflow görevi (Task) haline getiren operatördür.
* **`>>` Operatörü:** Görevlerin çalışma sırasını belirler. Paralel çalışacak işler liste içinde gruplanabilir:
  ```python
  start_pipeline >> [task_forex, task_sec] >> end_pipeline
  ```

---

## 🧪 5. Unit Test Mocking Hile Sayfası

API'lerin çökmesinden etkilenmeyen testler yazmak için sahte (mock) veri blokları oluşturup test çalıştırırız:
```python
MOCK_SEC_JSON = {
    "filings": {
        "recent": {
            "accessionNumber": ["0000320193-26-000013", "0000320193-26-999999"],
            "filingDate": ["2026-05-01", "2026-05-02"],
            "form": ["10-Q", "8-K"] # 8-K elenmeli
        }
    }
}

def test_sec_extractor_filtering():
    extractor = SECEdgarExtractor()
    df = extractor.parse_submissions_to_polars(MOCK_SEC_JSON, "AAPL")
    
    assert isinstance(df, pl.DataFrame)
    assert len(df) == 1 # 8-K elendiği için sadece 1 satır (10-Q) kalmalı
    assert df["filingDate"].dtype == pl.Date # Tip dönüşümü kontrolü
```

---

## 📈 6. Proje Çıktıları ve Veritabanı Şeması

| Tablo Adı | Kolonlar | Birincil Anahtar (PK) | İşlevi |
| :--- | :--- | :--- | :--- |
| **`fact_forex_rates`** | `timestamp` (TIMESTAMPTZ), `base_currency` (VARCHAR), `quote_currency` (VARCHAR), `rate` (NUMERIC) | `(base_currency, quote_currency, timestamp)` | Günlük döviz kurlarını saklar. USD bazlı fiyat verilerini yerel para birimlerine (EUR, TRY) dönüştürmek için kullanılır. |
| **`fact_sec_filings`** | `accession_number` (VARCHAR), `ticker` (VARCHAR), `cik` (VARCHAR), `form` (VARCHAR), `filing_date` (DATE), `report_date` (DATE), `primary_document` (VARCHAR) | `accession_number` | Şirketlerin bilanço açıklama tarihlerini tutar. Bilanço günlerinde hisse senedinde oluşan oynaklık (volatilite) artışlarını tespit etmek için kullanılır. |
