import re
from calendar import timegm
from datetime import UTC, datetime
from html import unescape

import feedparser

from kinfolk.contracts.items import Item


def parse_feed(xml_text: str, source_name: str) -> list[Item]:
    feed = feedparser.parse(xml_text)
    items = []

    for entry in feed.entries:
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()

        if not title or not link:
            continue

        summary = " ".join(
            unescape(re.sub(r"<[^>]+>", " ", entry.get("summary", ""))).split()
        )

        published_at = None
        if entry.get("published_parsed"):
            published_at = datetime.fromtimestamp(
                timegm(entry["published_parsed"]), UTC
            )

        items.append(
            Item(
                title=title,
                link=link,
                source=source_name,
                summary=summary,
                published=published_at,
            )
        )

    return items
