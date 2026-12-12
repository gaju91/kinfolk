import sqlite3
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).resolve().parents[1]


def migrate(conn: sqlite3.Connection, migrations_dir: Path = MIGRATIONS_DIR) -> None:
    current = conn.execute("PRAGMA user_version").fetchone()[0]

    for path in sorted(Path(migrations_dir).glob("*.sql")):
        version = int(path.name.split("_")[0])

        if version > current:
            conn.executescript(path.read_text())
            conn.execute(f"PRAGMA user_version = {version}")
            
            conn.commit()
