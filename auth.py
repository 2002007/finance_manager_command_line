
import hashlib
from db import get_connection

def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def register(username: str, password: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('INSERT INTO users (username, password) VALUES (?,?)', (username, _hash_password(password)))
        conn.commit()
        return True
    except Exception as e:
        # username exists or DB error
        return False
    finally:
        conn.close()

def login(username: str, password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    if row['password'] == _hash_password(password):
        return dict(row)
    return None
