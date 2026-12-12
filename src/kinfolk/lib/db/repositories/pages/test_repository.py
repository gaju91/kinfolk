from pathlib import Path

from kinfolk.lib.db.connection import connect
from kinfolk.lib.db.repositories.pages.repository import PageStore


def test_saving_the_same_url_twice_keeps_both_copies(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    store = PageStore(conn)

    store.save("https://example.com/feed", "old")
    store.save("https://example.com/feed", "new")

    bodies = [row[0] for row in conn.execute("SELECT body FROM pages ORDER BY id")]
    assert bodies == ["old", "new"]
