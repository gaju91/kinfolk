from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

from kinfolk.lib.http.fetcher.contracts import FetchResult

ALLOW_ALL = ["User-agent: *", "Allow: /"]
BLOCK_ALL = ["User-agent: *", "Disallow: /"]


class Fetcher:
    def __init__(self, user_agent: str, *, client: httpx.Client | None = None):
        self.user_agent = user_agent
        self._agent_name = user_agent.split("/")[0]
        self.client = client or httpx.Client(follow_redirects=True, timeout=20)
        self._rules: dict[str, RobotFileParser] = {}

    def fetch(self, url: str) -> FetchResult:
        parts = urlparse(url)
        origin = f"{parts.scheme}://{parts.netloc}"

        if not self._rules_for(origin).can_fetch(self._agent_name, url):
            return FetchResult(url, 0, "", blocked=True)

        try:
            response = self._get(url)
        except httpx.HTTPError:
            return FetchResult(url, 0, "")

        return FetchResult(url, response.status_code, response.text)

    def _get(self, url: str) -> httpx.Response:
        return self.client.get(url, headers={"User-Agent": self.user_agent})

    def _rules_for(self, origin: str) -> RobotFileParser:
        if origin in self._rules:
            return self._rules[origin]

        rules = RobotFileParser()

        try:
            response = self._get(f"{origin}/robots.txt")
        except httpx.HTTPError:
            rules.parse(BLOCK_ALL)
        else:
            if response.status_code == 200:
                rules.parse(response.text.splitlines())
            elif response.status_code < 500:
                rules.parse(ALLOW_ALL)
            else:
                rules.parse(BLOCK_ALL)

        self._rules[origin] = rules
        return rules
