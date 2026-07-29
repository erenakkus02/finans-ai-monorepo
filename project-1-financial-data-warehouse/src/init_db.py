import os
import logging
import psycopg2
from psycopg2 import OperationalError, DatabaseError
from db_connector import DBConnector

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("DBInit")

def create_database_if_not_exists():
    """
    Connects to the default 'postgres' database and creates 'financial_db'
    if it doesn't already exist.
    """
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", 5432))
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "erenakkus02")
    dbname = os.getenv("DB_NAME", "financial_db")

    logger.info(f"Checking if database '{dbname}' exists on {host}:{port}...")
    try:
        # Connect to default 'postgres' db
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname="postgres"
        )
        conn.autocommit = True
        
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (dbname,))
            exists = cur.fetchone()
            
            if not exists:
                logger.info(f"Database '{dbname}' does not exist. Creating...")
                cur.execute(f"CREATE DATABASE {dbname};")
                logger.info(f"Database '{dbname}' created successfully.")
            else:
                logger.info(f"Database '{dbname}' already exists.")
        
        conn.close()
    except OperationalError as e:
        logger.error(f"Failed to connect to local PostgreSQL instance. Is it running? Error: {e}")
        raise e
    except DatabaseError as e:
        logger.error(f"Database error while checking/creating '{dbname}': {e}")
        raise e

def main():
    logger.info("Initializing Financial Data Warehouse Database...")
    
    # Step 1: Ensure database exists
    create_database_if_not_exists()
    
    # Step 2: Connect and execute schema scripts
    db = DBConnector()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sql_dir = os.path.join(base_dir, "sql")
    
    scripts = [
        "01_schema.sql",
        "02_indexes_and_tuning.sql",
        "03_stored_procedures.sql"
    ]
    
    try:
        # Establish connection to financial_db
        db.get_connection()
        
        for script in scripts:
            script_path = os.path.join(sql_dir, script)
            logger.info(f"Running database script: {script}...")
            db.execute_script(script_path)
            
        logger.info("Database initialization completed successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    main()
