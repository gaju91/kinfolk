import sqlite3
from collections.abc import Iterable

from pydantic import TypeAdapter

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research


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


def get_unresearched_leads(conn: sqlite3.Connection) -> list[Lead]:
    rows = conn.execute(
        "SELECT id, verdict, company, country, reason, source, title, link, summary"
        " FROM leads WHERE status = 'new'"
    ).fetchall()

    return [
        Lead(
            id=id,
            verdict=verdict,
            company=company,
            country=country,
            reason=reason,
            source=source,
            title=title,
            link=link,
            summary=summary,
        )
        for id, verdict, company, country, reason, source, title, link, summary in rows
    ]


def save_research(conn: sqlite3.Connection, research: Research) -> None:
    conn.execute(
        "UPDATE leads SET website = ?, facts = ?, contacts = ?, status = 'researched' WHERE id = ?",
        (
            research.website,
            TypeAdapter(list[Fact]).dump_json(research.facts).decode(),
            TypeAdapter(list[Contact]).dump_json(research.contacts).decode(),
            research.lead_id,
        ),
    )
    conn.commit()
