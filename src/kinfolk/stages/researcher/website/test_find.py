from types import SimpleNamespace

from kinfolk.lib.http.fetcher import Fetcher, FetchResult
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.website.find import _is_company_site, find_website


class FakeFetcher(Fetcher):
    def __init__(self, body: str):
        self.body = body

    def fetch(self, url: str) -> FetchResult:
        return FetchResult(url, 200, self.body)


class FakeLlm(Llm):
    def __init__(self, reply: str):
        super().__init__()
        self.reply = reply

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        return SimpleNamespace(content=self.reply, tool_calls=[])


def test_a_page_the_model_says_is_another_company_is_rejected():
    spanish_narvo = FakeFetcher("<h1>Narvo</h1> Madrid fashion studio")

    assert not _is_company_site(
        FakeLlm("NO"),
        "any/model",
        spanish_narvo,
        "https://narvo.io",
        "NARVO",
        "Abu Dhabi AI startup",
    )


class WwwOnlyFetcher(Fetcher):
    def __init__(self):
        pass

    def fetch(self, url: str) -> FetchResult:
        if url.startswith("https://www.njdgames.com"):
            return FetchResult(url, 200, "<h1>NJD Games</h1> Saudi drift racing studio")

        return FetchResult(url, 0, "")


def test_a_site_that_only_answers_on_www_is_found():
    site = find_website(
        FakeLlm("YES"),
        "any/model",
        WwwOnlyFetcher(),
        "NJD Games",
        "Saudi Arabia",
        "Saudi gaming studio",
    )

    assert site == "https://www.njdgames.com"
