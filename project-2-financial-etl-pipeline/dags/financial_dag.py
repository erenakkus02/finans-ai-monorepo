import sys
import os
from datetime import datetime, timedelta
# pyrefly: ignore [missing-import]
from airflow import DAG
# pyrefly: ignore [missing-import]
from airflow.operators.python import PythonOperator
# pyrefly: ignore [missing-import]
from airflow.operators.empty import EmptyOperator

# Docker içindeki Python yoluna src klasörümüzü ekliyoruz.
# Böylece Airflow yazdığımız extractor ve loader sınıflarını import edebilir.
sys.path.append('/opt/airflow/src')

# pyrefly: ignore [missing-import]
from forex_extractor import ForexExtractor
# pyrefly: ignore [missing-import]
from sec_extractor import SECEdgarExtractor
# pyrefly: ignore [missing-import]
from db_connector import DBConnector
# pyrefly: ignore [missing-import]
from db_loader import DBLoader

# 1. Görev Fonksiyonu: Döviz kurlarını çeker ve DB'ye yazar
def fetch_and_load_forex():
    db = DBConnector()
    loader = DBLoader(db)
    extractor = ForexExtractor()
    
    try:
        xml_data = extractor.fetch_xml_data()
        df = extractor.parse_xml_to_polars(xml_data)
        loader.load_forex_rates(df)
    finally:
        db.close()

# 2. Görev Fonksiyonu: SEC Raporlarını çeker ve DB'ye yazar
def fetch_and_load_sec():
    db = DBConnector()
    loader = DBLoader(db)
    extractor = SECEdgarExtractor()
    
    tickers = ["AAPL", "MSFT"]
    
    try:
        for ticker in tickers:
            json_data = extractor.fetch_company_submissions(ticker)
            df = extractor.parse_submissions_to_polars(json_data, ticker)
            loader.load_sec_filings(df)
    finally:
        db.close()

# 3. DAG Yapılandırma ve Zamanlama Ayarları
default_args = {
    'owner': 'quant_team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 2, # Hata alırlarsa 2 kez yeniden dene
    'retry_delay': timedelta(minutes=5), # Tekrar denemeden önce 5 dakika bekle
}

# DAG Tanımı (Hergün Gece Yarısı Çalışacak Şekilde Zamanlandı)
with DAG(
    dag_id='financial_etl_orchestrator',
    default_args=default_args,
    description='ECB Forex ve SEC EDGAR Veri Boru Hattı',
    schedule_interval='@daily', # Günlük Çalışma
    catchup=False, # DAG kapalıyken geçmiş günleri çalıştırmaya çalışma
    tags=['finance', 'etl', 'polars'],
) as dag:

    # Başlangıç ve bitiş için boş (dummy) kontrol düğümleri
    start_pipeline = EmptyOperator(task_id='start_pipeline')
    end_pipeline = EmptyOperator(task_id='end_pipeline')

    # Python operatorleri ile görev tanımları
    task_forex = PythonOperator(
        task_id='fetch_and_load_forex_rates',
        python_callable=fetch_and_load_forex
    )

    task_sec = PythonOperator(
        task_id='fetch_and_load_sec_filings',
        python_callable=fetch_and_load_sec
    )

    # 4. İş Akışı Bağımlılıkları (Veri Akış Diyagramı)
    # Start -> Forex ve SEC paralel çalışır -> End
    start_pipeline >> [task_forex, task_sec] >> end_pipeline