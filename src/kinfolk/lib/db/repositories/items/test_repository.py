from pathlib import Path

from kinfolk.contracts.items import Item

from kinfolk.lib.db.connection import connect
from kinfolk.lib.db.repositories.items import save_items


def test_saving_the_same_item_twice_keeps_one_row(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    item = Item(title="Acme raises $5M", link="https://example.com/acme", source="Wamda")

    save_items(conn, [item])
    save_items(conn, [item])

    assert conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 1
