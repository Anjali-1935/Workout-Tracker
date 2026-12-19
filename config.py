import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "user": os.getenv("DB_USER", "system"),
    "password": os.getenv("DB_PASSWORD", ""),
    "dsn": os.getenv("DB_DSN", "localhost:1521/orcl"),
}

ORACLE_CLIENT_DIR = os.getenv(
    "ORACLE_CLIENT_DIR", r"C:\oracle\product\10.2.0\db_1\BIN"
)