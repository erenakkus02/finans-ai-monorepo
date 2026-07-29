import os
import logging
import psycopg2
from psycopg2 import extras, DatabaseError, OperationalError
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("DBConnector")

class DBConnector:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", 5432))
        self.dbname = os.getenv("DB_NAME", "financial_db")
        self.user = os.getenv("DB_USER", "postgres")
        self.password = os.getenv("DB_PASSWORD", "erenakkus02")
        self._connection = None

    def get_connection(self):
        if self._connection is None or self._connection.closed != 0:
            try:
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    dbname=self.dbname,
                    user=self.user,
                    password=self.password
                )
                self._connection.autocommit = False
            except OperationalError as e:
                logger.error(f"Veritabanı bağlantı hatası: {e}")
                raise e
        return self._connection

    def execute_non_query(self, query: str, params: tuple = None) -> int:
        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                cur.execute(query, params)
                rowcount = cur.rowcount
                conn.commit()
                return rowcount
            except DatabaseError as e:
                conn.rollback()
                raise e

    def execute_batch(self, sql: str, params_list: list) -> None:
        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                extras.execute_batch(cur, sql, params_list, page_size=500)
                conn.commit()
            except DatabaseError as e:
                conn.rollback()
                raise e

    def execute_script(self, script_path: str) -> None:
        """
        Verilen dosya yolundaki SQL betiğini okur ve veritabanında çalıştırır.
        """
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"SQL betik dosyası bulunamadı: {script_path}")

        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                logger.info(f"SQL betiği çalıştırılıyor: {os.path.basename(script_path)}...")
                cur.execute(sql_script)
                conn.commit()
                logger.info("SQL betiği başarıyla çalıştırıldı ve commit edildi.")
            except DatabaseError as e:
                conn.rollback()
                logger.error(f"SQL betik çalıştırma hatası: {e}")
                raise e

    def close(self):
        if self._connection and self._connection.closed == 0:
            self._connection.close()