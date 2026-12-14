from pathlib import Path
from types import SimpleNamespace

from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research

from kinfolk.lib.db import connect, save_leads, save_research
from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check.prompt import SYSTEM_PROMPT as CHECK_PROMPT
from kinfolk.stages.writer.draft import draft_leads


class FakeLlm(Llm):
    """Writes a fixed draft, and passes it when asked to check."""

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        if system == CHECK_PROMPT:
            return SimpleNamespace(content='{"unsupported": []}', tool_calls=[])

        reply = '{"sentences": [{"text": "Ziina is licensed by the Central Bank.", "sources": ["F1"]}]}'
        return SimpleNamespace(content=reply, tool_calls=[])


def lead(id: str, company: str) -> Lead:
    return Lead(id=id, verdict="yes", company=company, reason="r", source="Wamda", title="t", link="l")


def test_a_lead_with_facts_is_drafted_and_a_lead_without_facts_is_left_researched(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(conn, [lead("a1", "Ziina"), lead("b2", "OORI")])
    fact = Fact(claim="Licensed.", quote="Licensed by the Central Bank", url="https://ziina.com")
    save_research(conn, Research(lead_id="a1", website="https://ziina.com", facts=[fact], stopped_because="finished"))
    save_research(conn, Research(lead_id="b2", website="https://oori.sa", stopped_because="finished"))

    draft_leads(FakeLlm(), "writer", "checker", conn, "me", "style")

    statuses = dict(conn.execute("SELECT company, status FROM leads").fetchall())
    assert statuses == {"Ziina": "drafted", "OORI": "researched"}
