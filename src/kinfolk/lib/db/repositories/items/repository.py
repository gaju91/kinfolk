import sqlite3
from collections.abc import Iterable

from kinfolk.contracts.items import Item


def save_items(conn: sqlite3.Connection, items: Iterable[Item]) -> None:
    rows = [
        (
            item.id,
            item.title,
            item.link,
            item.source,
            item.summary,
            item.published.isoformat() if item.published else None,
            item.fetched_at.isoformat(),
        )
        for item in items
    ]

    conn.executemany(
        "INSERT OR IGNORE INTO items (id, title, link, source, summary, published, fetched_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
