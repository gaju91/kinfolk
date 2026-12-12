from pathlib import Path

import httpx
from pydantic import HttpUrl

from kinfolk.config.sources import Source
from kinfolk.lib.db import PageStore, connect
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.stages.sources.download.feeds import download_feeds


def test_a_failing_feed_is_skipped_and_the_others_are_still_saved(tmp_path: Path):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        if request.url.host == "down.example.com":
            return httpx.Response(500)
        return httpx.Response(200, text="<rss/>")

    fetcher = Fetcher("kinfolk/0.1", client=httpx.Client(transport=httpx.MockTransport(handler)))
    conn = connect(tmp_path / "test.db")
    sources = [
        Source(name="Down", type="rss", url=HttpUrl("https://down.example.com/feed")),
        Source(name="Up", type="rss", url=HttpUrl("https://up.example.com/feed")),
    ]

    download_feeds(sources, fetcher, PageStore(conn))

    saved = conn.execute("SELECT url FROM pages").fetchall()
    assert saved == [("https://up.example.com/feed",)]
