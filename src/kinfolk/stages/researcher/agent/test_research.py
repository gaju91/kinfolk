from types import SimpleNamespace

from kinfolk.lib.http.fetcher import Fetcher, FetchResult
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.agent.research import research_company
from kinfolk.stages.researcher.agent.tools import ResearchTools


class FakeFetcher(Fetcher):
    def __init__(self):
        self.fetched: list[str] = []

    def fetch(self, url: str) -> FetchResult:
        self.fetched.append(url)

        return FetchResult(
            url, 200, '<p>About us</p><a href="/contact">Contact</a><a href="mailto:hello@ziina.com">Mail</a>'
        )


def call(name: str, arguments: str = "{}"):
    return SimpleNamespace(id="1", function=SimpleNamespace(name=name, arguments=arguments))


class ScriptedLlm(Llm):
    """Replies with one scripted turn at a time."""

    def __init__(self, turns: list[list]):
        super().__init__()
        self.turns = turns

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        tool_calls = self.turns.pop(0)

        return SimpleNamespace(tool_calls=tool_calls, model_dump=lambda exclude_none=True: {"role": "assistant"})


def test_a_page_outside_the_company_website_is_never_fetched():
    fetcher = FakeFetcher()
    tools = ResearchTools(fetcher, "https://ziina.com")

    tools.fetch_page("https://linkedin.com/company/ziina")

    assert fetcher.fetched == []


def test_the_loop_reads_the_pages_the_model_asks_for_and_stops_on_finish():
    fetcher = FakeFetcher()
    llm = ScriptedLlm(
        [
            [call("fetch_page", '{"url": "https://ziina.com"}')],
            [call("fetch_page", '{"url": "https://ziina.com/contact"}')],
            [call("finish")],
        ]
    )

    result = research_company(llm, "any/model", fetcher, "lead1", "Ziina", "https://ziina.com")

    assert result.pages_read == ["https://ziina.com", "https://ziina.com/contact"]
    assert result.stopped_because == "finished"


def test_a_fact_whose_quote_is_not_on_the_page_is_rejected():
    tools = ResearchTools(FakeFetcher(), "https://ziina.com")
    tools.fetch_page("https://ziina.com")

    tools.add_facts(
        "https://ziina.com",
        [
            {"claim": "Ziina has an about page.", "quote": "About us"},
            {"claim": "Ziina has 500 staff.", "quote": "a team of 500 people"},
        ],
    )

    assert [f.claim for f in tools.facts] == ["Ziina has an about page."]


def test_a_contact_that_is_not_on_the_page_is_rejected():
    tools = ResearchTools(FakeFetcher(), "https://ziina.com")
    tools.fetch_page("https://ziina.com")

    tools.add_contacts(
        "https://ziina.com",
        [
            {"kind": "email", "value": "hello@ziina.com", "owner": "company"},
            {"kind": "email", "value": "faisal@ziina.com", "owner": "person", "person": "Faisal Toukan"},
            {"kind": "email", "value": "hello@ziina.c", "owner": "company"},
            {"kind": "email", "value": "hello@ziina.com", "owner": "company"},
        ],
    )

    assert [c.value for c in tools.contacts] == ["hello@ziina.com"]
