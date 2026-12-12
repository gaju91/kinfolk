import sqlite3
from datetime import UTC, datetime


class PageStore:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def save(self, url: str, body: str) -> None:
        self.conn.execute(
            "INSERT INTO pages (url, fetched_at, body) VALUES (?, ?, ?)",
            (url, datetime.now(UTC).isoformat(), body),
        )
        self.conn.commit()
