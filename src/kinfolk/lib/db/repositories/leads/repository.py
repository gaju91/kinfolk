import sqlite3
from collections.abc import Iterable

from kinfolk.contracts.leads import Lead


def save_leads(conn: sqlite3.Connection, leads: Iterable[Lead]) -> None:
    rows = [
        (
            lead.id,
            lead.verdict,
            lead.company,
            lead.country,
            lead.reason,
            lead.source,
            lead.title,
            lead.link,
            lead.summary,
            lead.created_at.isoformat(),
        )
        for lead in leads
    ]

    conn.executemany(
        "INSERT OR IGNORE INTO leads"
        " (id, verdict, company, country, reason, source, title, link, summary, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
