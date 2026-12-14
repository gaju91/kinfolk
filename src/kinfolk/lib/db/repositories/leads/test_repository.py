from pathlib import Path

from kinfolk.contracts.checks import Check, Problem
from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research

from kinfolk.lib.db.connection import connect
from kinfolk.lib.db.repositories.leads import (
    get_researched_leads,
    get_unresearched_leads,
    save_draft,
    save_leads,
    save_research,
)


def test_a_researched_lead_moves_from_unresearched_to_researched_with_its_facts(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(
        conn,
        [Lead(id="a1", verdict="yes", company="Ziina", reason="raised", source="Wamda", title="t", link="l")],
    )
    fact = Fact(claim="Ziina is licensed.", quote="Licensed by the Central Bank", url="https://ziina.com")
    research = Research(lead_id="a1", website="https://ziina.com", facts=[fact], stopped_because="finished")

    assert [lead.id for lead in get_unresearched_leads(conn)] == ["a1"]

    save_research(conn, research)

    assert get_unresearched_leads(conn) == []
    [lead] = get_researched_leads(conn)
    assert lead.website == "https://ziina.com"
    assert lead.facts == [fact]


def test_a_draft_that_failed_its_check_is_saved_flagged_with_its_problems(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(conn, [Lead(id="a1", verdict="yes", company="Ziina", reason="raised", source="Wamda", title="t", link="l")])
    save_research(conn, Research(lead_id="a1", website="https://ziina.com", stopped_because="finished"))
    draft = Draft(lead_id="a1", sentences=[Sentence(text="Ziina has 90,000 customers.", sources=["F1"])])
    problem = Problem(sentence="Ziina has 90,000 customers.", reason="no customer count in the source")

    save_draft(conn, draft, Check(lead_id="a1", problems=[problem]))

    assert get_researched_leads(conn) == []
    status, saved_draft, saved_problems = conn.execute(
        "SELECT status, draft, problems FROM leads WHERE id = 'a1'"
    ).fetchone()
    assert status == "flagged"
    assert Draft.model_validate_json(saved_draft) == draft
    assert problem.reason in saved_problems
