from pathlib import Path
from types import SimpleNamespace

from kinfolk.contracts.leads import Lead

from kinfolk.lib.db import connect, save_leads
from kinfolk.lib.http.fetcher import Fetcher, FetchResult
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.research import research_leads


class NoSiteFetcher(Fetcher):
    def __init__(self):
        pass

    def fetch(self, url: str) -> FetchResult:
        return FetchResult(url, 404, "")


class RecordingLlm(Llm):
    def __init__(self):
        super().__init__()
        self.prompts: list[str] = []

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        prompt = messages[0]["content"]
        self.prompts.append(prompt)

        if "BAD" in prompt:
            raise RuntimeError("the provider is down")

        return SimpleNamespace(content="NONE", tool_calls=[])


def lead(id: str, company: str) -> Lead:
    return Lead(id=id, verdict="yes", company=company, reason="raised", source="Wamda", title="t", link="l")


def test_researched_leads_are_not_researched_again_on_the_next_run(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(conn, [lead("a1", "SILQ")])
    llm = RecordingLlm()

    research_leads(llm, "any/model", NoSiteFetcher(), conn)
    research_leads(llm, "any/model", NoSiteFetcher(), conn)

    assert len(llm.prompts) == 1
    assert conn.execute("SELECT status FROM leads").fetchall() == [("researched",)]


def test_a_failed_lead_stays_new_and_does_not_stop_the_others(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(conn, [lead("a1", "SILQ"), lead("b2", "BAD")])

    research_leads(RecordingLlm(), "any/model", NoSiteFetcher(), conn)

    assert conn.execute("SELECT company, status FROM leads ORDER BY company").fetchall() == [
        ("BAD", "new"),
        ("SILQ", "researched"),
    ]
