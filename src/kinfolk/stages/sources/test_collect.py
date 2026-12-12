from pathlib import Path

import httpx
from pydantic import HttpUrl

from kinfolk.config.sources import Source
from kinfolk.lib.db import connect
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.stages.sources.collect import collect_items

FEED = """<rss version="2.0"><channel><title>t</title>
  <item><title>Acme raises $4M</title><link>https://example.com/acme</link></item>
</channel></rss>"""


def test_a_failing_feed_is_skipped_and_the_others_are_still_collected(tmp_path: Path):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        if request.url.host == "down.example.com":
            return httpx.Response(500)
        return httpx.Response(200, text=FEED)

    fetcher = Fetcher("kinfolk/0.1", client=httpx.Client(transport=httpx.MockTransport(handler)))
    conn = connect(tmp_path / "test.db")
    sources = [
        Source(name="Down", type="rss", url=HttpUrl("https://down.example.com/feed")),
        Source(name="Up", type="rss", url=HttpUrl("https://up.example.com/feed")),
    ]

    collect_items(sources, fetcher, conn)

    assert conn.execute("SELECT url FROM pages").fetchall() == [("https://up.example.com/feed",)]
    assert conn.execute("SELECT source, title FROM items").fetchall() == [("Up", "Acme raises $4M")]
