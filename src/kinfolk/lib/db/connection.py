import sqlite3
from pathlib import Path

from kinfolk.lib.db.migrations.scripts.migrate import migrate


def connect(db_path: Path) -> sqlite3.Connection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    migrate(conn)

    return conn
