import httpx

from kinfolk.lib.http.fetcher.contracts import FetchResult


class Fetcher:
    def __init__(self, user_agent: str, *, client: httpx.Client | None = None):
        self.user_agent = user_agent
        self.client = client or httpx.Client(follow_redirects=True, timeout=20)

    def fetch(self, url: str) -> FetchResult:
        try:
            response = self.client.get(url, headers={"User-Agent": self.user_agent})
        except httpx.HTTPError:
            return FetchResult(url, 0, "")

        return FetchResult(url, response.status_code, response.text)
