import oracledb
from wiki_engine.config import (
    ORACLE_HOST, ORACLE_PORT, ORACLE_SERVICE,
    ORACLE_USER, ORACLE_PASSWORD
)

def get_connection():
    """Return a thin-mode Oracle connection."""
    return oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=f"{ORACLE_HOST}:{ORACLE_PORT}/{ORACLE_SERVICE}"
    )

def verify_connection():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 'Oracle OK' FROM dual")
            row = cur.fetchone()
            print(f"✅ DB connection: {row[0]}")