import sqlite3
import json
import base64
from cryptography.fernet import Fernet
import hashlib
from app.config import SECRET

# Derive encryption key from SECRET
key = hashlib.sha256(SECRET).digest()[:32]
cipher = Fernet(base64.urlsafe_b64encode(key))

DB = "data/once.db"

conn = sqlite3.connect(DB, check_same_thread=False)
conn.execute(
    "CREATE TABLE IF NOT EXISTS dataset (id TEXT PRIMARY KEY, encrypted_data TEXT, timestamp REAL)"
)

def store_data(packet_id: str, data: dict):
    import time
    now = time.time()
    data_json = json.dumps(data)
    encrypted = cipher.encrypt(data_json.encode()).decode()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO dataset VALUES (?, ?, ?)",
        (packet_id, encrypted, now)
    )
    conn.commit()

def retrieve_data(packet_id: str) -> dict:
    cur = conn.cursor()
    cur.execute(
        "SELECT encrypted_data FROM dataset WHERE id = ?",
        (packet_id,)
    )
    row = cur.fetchone()
    if row:
        decrypted = cipher.decrypt(row[0].encode()).decode()
        return json.loads(decrypted)
    return None
