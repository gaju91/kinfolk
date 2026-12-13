from pathlib import Path

from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research

from kinfolk.lib.db.connection import connect
from kinfolk.lib.db.repositories.leads import (
    get_researched_leads,
    get_unresearched_leads,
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
