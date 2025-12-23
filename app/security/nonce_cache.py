import sqlite3
import time
from app.config import NONCE_TTL_SECONDS


DB = "data/nonce.db"

conn = sqlite3.connect(DB, check_same_thread=False)
conn.execute(
    "CREATE TABLE IF NOT EXISTS nonce (value TEXT PRIMARY KEY, ts REAL)"
)


def check_and_store(nonce: str) -> bool:
    now = time.time()
    cur = conn.cursor()

    # Remove expired nonces
    cur.execute(
        "DELETE FROM nonce WHERE ts < ?",
        (now - NONCE_TTL_SECONDS,)
    )

    # Check replay
    cur.execute(
        "SELECT 1 FROM nonce WHERE value = ?",
        (nonce,)
    )

    if cur.fetchone():
        return False

    # Store new nonce
    cur.execute(
        "INSERT INTO nonce VALUES (?, ?)",
        (nonce, now)
    )
    conn.commit()

    return True
