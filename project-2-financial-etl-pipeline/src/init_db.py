import os
import logging
from db_connector import DBConnector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DBInit")

def main():
    logger.info("Docker TimescaleDB veritabanı ilklendiriliyor...")
    db = DBConnector()
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sql_path = os.path.join(base_dir, "sql", "01_init_db.sql")
    
    try:
        # sql dosyasını çalıştır
        db.execute_script(sql_path)
        logger.info("Veritabanı tabloları, hypertables ve fonksiyonlar başarıyla oluşturuldu!")
    except Exception as e:
        logger.error(f"Veritabanı kurulum hatası: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()