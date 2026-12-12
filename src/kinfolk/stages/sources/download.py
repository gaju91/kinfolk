import logging

from kinfolk.config.sources import Source
from kinfolk.lib.db import PageStore
from kinfolk.lib.http.fetcher import Fetcher

log = logging.getLogger(__name__)


def download_feeds(sources: list[Source], fetcher: Fetcher, store: PageStore) -> None:
    for source in sources:
        url = str(source.url)
        result = fetcher.fetch(url)

        if result.blocked:
            log.warning("%s: blocked by robots.txt", source.name)
        elif result.status != 200:
            log.warning("%s: failed with status %s", source.name, result.status)
        else:
            store.save(url, result.body)
            log.info("%s: saved %d characters", source.name, len(result.body))
