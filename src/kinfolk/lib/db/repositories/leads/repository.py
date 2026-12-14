import sqlite3
from collections.abc import Iterable

from pydantic import TypeAdapter

from kinfolk.contracts.checks import Check, Problem
from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.drafts import Draft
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


def get_researched_leads(conn: sqlite3.Connection) -> list[Lead]:
    rows = conn.execute(
        "SELECT id, verdict, company, country, reason, source, title, link, summary,"
        " website, facts, contacts FROM leads WHERE status = 'researched'"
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
            website=website,
            facts=TypeAdapter(list[Fact]).validate_json(facts),
            contacts=TypeAdapter(list[Contact]).validate_json(contacts),
        )
        for id, verdict, company, country, reason, source, title, link, summary, website, facts, contacts in rows
    ]


def save_draft(conn: sqlite3.Connection, draft: Draft, check: Check) -> None:
    """A draft that passed the check is 'drafted'. One that failed is 'flagged': a person reads
    its problems before sending."""
    conn.execute(
        "UPDATE leads SET draft = ?, problems = ?, status = ? WHERE id = ?",
        (
            draft.model_dump_json(),
            TypeAdapter(list[Problem]).dump_json(check.problems).decode(),
            "drafted" if check.passed else "flagged",
            draft.lead_id,
        ),
    )
    conn.commit()


def get_drafted_leads(conn: sqlite3.Connection) -> list[Lead]:
    """Leads with a draft: 'drafted' passed the check, 'flagged' did not."""
    rows = conn.execute(
        "SELECT id, verdict, company, country, reason, source, title, link, summary,"
        " website, facts, contacts, draft, problems FROM leads"
        " WHERE status IN ('drafted', 'flagged')"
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
            website=website,
            facts=TypeAdapter(list[Fact]).validate_json(facts),
            contacts=TypeAdapter(list[Contact]).validate_json(contacts),
            draft=Draft.model_validate_json(draft),
            problems=TypeAdapter(list[Problem]).validate_json(problems),
        )
        for (
            id,
            verdict,
            company,
            country,
            reason,
            source,
            title,
            link,
            summary,
            website,
            facts,
            contacts,
            draft,
            problems,
        ) in rows
    ]


def mark_reported(conn: sqlite3.Connection, lead_id: str) -> None:
    """The lead's card was sent to the person, so it is not sent again."""
    conn.execute("UPDATE leads SET status = 'reported' WHERE id = ?", (lead_id,))
    conn.commit()
