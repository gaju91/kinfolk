import logging

from kinfolk.config.sources import Source

from kinfolk.lib.http.fetcher import Fetcher

log = logging.getLogger(__name__)


def download_feed(source: Source, fetcher: Fetcher) -> str | None:
    result = fetcher.fetch(str(source.url))

    if result.blocked:
        log.warning("%s: blocked by robots.txt", source.name)
        return None

    if result.status != 200:
        log.warning("%s: failed with status %s", source.name, result.status)
        return None

    return result.body
