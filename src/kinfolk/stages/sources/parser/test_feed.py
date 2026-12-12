from datetime import UTC, datetime

from kinfolk.stages.sources.parser.feed import parse_feed

FEED = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel><title>t</title>
  <item>
    <title>Acme raises $4M</title>
    <link>https://example.com/acme</link>
    <pubDate>Fri, 11 Dec 2026 02:01:39 +0200</pubDate>
    <description>&lt;p&gt;Acme &amp;amp; Co raised &lt;b&gt;$4M&lt;/b&gt;.&lt;/p&gt;</description>
  </item>
  <item>
    <title></title>
    <link>https://example.com/no-title</link>
  </item>
  <item>
    <title>No link here</title>
  </item>
</channel></rss>"""


def test_entry_becomes_an_item_with_plain_text_summary_and_utc_date():
    [item] = parse_feed(FEED, "Wamda")

    assert item.title == "Acme raises $4M"
    assert item.link == "https://example.com/acme"
    assert item.source == "Wamda"
    assert item.summary == "Acme & Co raised $4M ."
    assert item.published == datetime(2026, 12, 11, 0, 1, 39, tzinfo=UTC)


def test_entries_without_a_title_or_link_are_skipped_not_fatal():
    items = parse_feed(FEED, "Wamda")

    assert [item.link for item in items] == ["https://example.com/acme"]
