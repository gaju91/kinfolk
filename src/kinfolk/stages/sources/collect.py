import logging
import sqlite3

from kinfolk.config.sources import Source
from kinfolk.lib.db import save_items, save_page
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.stages.sources.download import download_feed
from kinfolk.stages.sources.parser import parse_feed

log = logging.getLogger(__name__)


def collect_items(sources: list[Source], fetcher: Fetcher, conn: sqlite3.Connection) -> None:
    for source in sources:
        body = download_feed(source, fetcher)

        if body is None:
            continue

        save_page(conn, str(source.url), body)

        items = parse_feed(body, source.name)
        save_items(conn, items)

        log.info("%s: %d items", source.name, len(items))
