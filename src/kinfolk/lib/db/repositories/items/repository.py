import sqlite3
from collections.abc import Iterable
from datetime import datetime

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


def get_new_items(conn: sqlite3.Connection) -> list[Item]:
    rows = conn.execute(
        "SELECT title, link, source, summary, published, fetched_at FROM items WHERE status = 'new'"
    ).fetchall()

    return [
        Item(
            title=title,
            link=link,
            source=source,
            summary=summary,
            published=datetime.fromisoformat(published) if published else None,
            fetched_at=datetime.fromisoformat(fetched_at),
        )
        for title, link, source, summary, published, fetched_at in rows
    ]


def set_item_status(conn: sqlite3.Connection, item_id: str, status: str) -> None:
    conn.execute("UPDATE items SET status = ? WHERE id = ?", (status, item_id))
    conn.commit()
