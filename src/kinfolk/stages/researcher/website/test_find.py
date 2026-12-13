from kinfolk.lib.http.fetcher import Fetcher, FetchResult

from kinfolk.stages.researcher.website.find import _is_company_site


class FakeFetcher(Fetcher):
    def __init__(self, body: str):
        self.body = body

    def fetch(self, url: str) -> FetchResult:
        return FetchResult(url, 200, self.body)


def test_a_page_of_another_company_with_the_same_name_is_rejected():
    spanish_narvo = FakeFetcher("<h1>Narvo</h1> Madrid fashion studio")

    assert not _is_company_site(spanish_narvo, "https://narvo.io", "NARVO", "UAE")
