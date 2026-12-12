from pathlib import Path

from kinfolk.lib.db.connection import connect
from kinfolk.lib.db.repositories.pages.repository import save_page


def test_saving_the_same_url_twice_keeps_both_copies(tmp_path: Path):
    conn = connect(tmp_path / "test.db")

    save_page(conn, "https://example.com/feed", "old")
    save_page(conn, "https://example.com/feed", "new")

    bodies = [row[0] for row in conn.execute("SELECT body FROM pages ORDER BY id")]
    assert bodies == ["old", "new"]
