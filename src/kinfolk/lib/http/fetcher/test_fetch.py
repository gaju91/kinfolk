from collections.abc import Callable

import httpx

from kinfolk.lib.http.fetcher.fetcher import Fetcher


def make_fetcher(
    handler: Callable[[httpx.Request], httpx.Response],
    robots_status: int = 404,
    robots_text: str = "",
) -> Fetcher:
    def routed(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(robots_status, text=robots_text)
        return handler(request)

    client = httpx.Client(transport=httpx.MockTransport(routed))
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
    assert not result.blocked


def test_url_disallowed_by_robots_is_blocked_and_never_requested():
    requested: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request.url.path)
        return httpx.Response(200, text="ok")

    fetcher = make_fetcher(handler, robots_text="User-agent: *\nDisallow: /feed\n", robots_status=200)
    result = fetcher.fetch("https://example.com/feed")

    assert result.blocked
    assert requested == []


def test_robots_server_error_blocks_the_fetch():
    fetcher = make_fetcher(lambda _request: httpx.Response(200, text="ok"), robots_status=503)

    assert fetcher.fetch("https://example.com/feed").blocked
