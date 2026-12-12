import sqlite3
from pathlib import Path

from kinfolk.lib.db.migrations.scripts.migrate import migrate


def version(conn: sqlite3.Connection) -> int:
    return conn.execute("PRAGMA user_version").fetchone()[0]


def test_applied_migrations_are_not_applied_again(tmp_path: Path):
    (tmp_path / "001_create_a.sql").write_text("CREATE TABLE a (x INTEGER);")
    conn = sqlite3.connect(tmp_path / "test.db")

    migrate(conn, tmp_path)
    migrate(conn, tmp_path)  # would fail with "table a already exists" if it re-ran 001

    assert version(conn) == 1


def test_a_new_migration_is_applied_to_an_existing_database(tmp_path: Path):
    (tmp_path / "001_create_a.sql").write_text("CREATE TABLE a (x INTEGER);")
    conn = sqlite3.connect(tmp_path / "test.db")
    migrate(conn, tmp_path)

    (tmp_path / "002_create_b.sql").write_text("CREATE TABLE b (y INTEGER);")
    migrate(conn, tmp_path)

    assert version(conn) == 2
    conn.execute("SELECT y FROM b")  # raises if table b was not created
