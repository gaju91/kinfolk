import sqlite3
from datetime import UTC, datetime


def save_page(conn: sqlite3.Connection, url: str, body: str) -> None:
    conn.execute(
        "INSERT INTO pages (url, fetched_at, body) VALUES (?, ?, ?)",
        (url, datetime.now(UTC).isoformat(), body),
    )
    conn.commit()
