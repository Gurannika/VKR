import mysql.connector
from config import config
import logging

logging.basicConfig(level=logging.DEBUG)

def get_db_connection():
    logging.debug(f"Connecting to DB with config: {config}")
    
    conn = mysql.connector.connect(**config)
    
    # Жестко синхронизируем кодировку соединения
    conn.set_charset_collation('utf8mb4', 'utf8mb4_unicode_ci')
    
    return conn