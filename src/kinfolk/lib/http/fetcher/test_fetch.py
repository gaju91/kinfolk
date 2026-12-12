from collections.abc import Callable

import httpx

from kinfolk.lib.http.fetcher.fetcher import Fetcher


def make_fetcher(handler: Callable[[httpx.Request], httpx.Response]) -> Fetcher:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return Fetcher("kinfolk/0.1", client=client)


def test_sends_the_user_agent():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers["user-agent"])
        return httpx.Response(200, text="ok")

    make_fetcher(handler).fetch("https://example.com/feed")

    assert seen == ["kinfolk/0.1"]


def test_network_failure_returns_status_zero():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down")

    result = make_fetcher(handler).fetch("https://example.com/feed")

    assert result.status == 0
    assert result.body == ""
