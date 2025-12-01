import sqlite3
from datetime import datetime

class LoggerError(Exception):
    pass

class SQLiteLogger:
    def __init__(self, db_path: str):
        self.db_path = db_path
        import os
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    path TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    async def log(self, city: str, timestamp: datetime, path: str):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                "INSERT INTO requests (city, timestamp, path) VALUES (?, ?, ?)",
                (city, timestamp.isoformat(), path),
            )
            conn.commit()
        finally:
            conn.close()

    def query_recent(self, limit: int = 10):
        conn = sqlite3.connect(self.db_path)
        try:
            cur = conn.execute("SELECT city, timestamp, path FROM requests ORDER BY id DESC LIMIT ?", (limit,))
            return cur.fetchall()
        finally:
            conn.close()
