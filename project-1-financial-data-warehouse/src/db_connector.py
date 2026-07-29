import os
import logging
import psycopg2
from psycopg2 import extras, DatabaseError, OperationalError
from dotenv import load_dotenv

# Configure logging format and level
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("DBConnector")

# Load environment variables from .env file
load_dotenv()

class DBConnector:
    """
    PostgreSQL & TimescaleDB Connector using Object-Oriented Programming principles.
    Manages connections, transaction sessions, and provides secure execution methods
    to protect against SQL Injection and ensure connection teardown.
    """

    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", 5432))
        self.dbname = os.getenv("DB_NAME", "financial_db")
        self.user = os.getenv("DB_USER", "quant_user")
        self.password = os.getenv("DB_PASSWORD", "quant_secure_password_123")
        self._connection = None

    def get_connection(self):
        """
        Creates and returns a connection to the database.
        Implements lazy initialization and reuse of the active connection.
        """
        if self._connection is None or self._connection.closed != 0:
            try:
                logger.info(f"Connecting to database {self.dbname} at {self.host}:{self.port}...")
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    dbname=self.dbname,
                    user=self.user,
                    password=self.password
                )
                # Ensure Autocommit is False to manage transactions explicitly via commit/rollback
                self._connection.autocommit = False
                logger.info("Connection established successfully.")
            except OperationalError as e:
                logger.error(f"Database connection failed. Is the Docker container running? Error: {e}")
                raise e
        return self._connection

    def execute_query(self, query: str, params: tuple = None) -> list:
        """
        Executes a SELECT query and returns the matching rows.
        Uses parameterized queries to prevent SQL Injection.
        """
        conn = self.get_connection()
        # DictCursor allows fetching rows as dictionaries where keys are column names
        with conn.cursor(cursor_factory=extras.DictCursor) as cur:
            try:
                cur.execute(query, params)
                results = cur.fetchall()
                conn.commit()
                return [dict(row) for row in results]
            except DatabaseError as e:
                conn.rollback()
                logger.error(f"Error executing SELECT query: {e}")
                raise e

    def execute_non_query(self, query: str, params: tuple = None) -> int:
        """
        Executes INSERT, UPDATE, DELETE queries.
        Returns the number of affected rows.
        """
        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                cur.execute(query, params)
                rowcount = cur.rowcount
                conn.commit()
                return rowcount
            except DatabaseError as e:
                conn.rollback()
                logger.error(f"Error executing write query: {e}")
                raise e

    def execute_batch(self, sql: str, params_list: list) -> None:
        """
        Efficiently executes bulk operations using psycopg2's execute_batch utility.
        This reduces network round-trips compared to running standard INSERT loops.
        """
        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                logger.info(f"Executing batch of size {len(params_list)}...")
                extras.execute_batch(cur, sql, params_list, page_size=500)
                conn.commit()
                logger.info("Batch execution completed and committed.")
            except DatabaseError as e:
                conn.rollback()
                logger.error(f"Error executing batch: {e}")
                raise e

    def execute_script(self, script_path: str) -> None:
        """
        Reads and executes an entire SQL script file (e.g. schema creation).
        Useful for DB migrations or stored procedure setups.
        """
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"SQL Script file not found at: {script_path}")

        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        conn = self.get_connection()
        with conn.cursor() as cur:
            try:
                logger.info(f"Executing script {os.path.basename(script_path)}...")
                cur.execute(sql_script)
                conn.commit()
                logger.info(f"Script {os.path.basename(script_path)} executed and committed.")
            except DatabaseError as e:
                conn.rollback()
                logger.error(f"Error executing script {script_path}: {e}")
                raise e

    def close(self):
        """Closes the active database connection."""
        if self._connection and self._connection.closed == 0:
            self._connection.close()
            logger.info("Database connection closed.")
