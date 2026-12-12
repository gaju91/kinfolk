import logging
from pathlib import Path

from kinfolk.config.env import env
from kinfolk.config.sources import load_sources
from kinfolk.lib.db import PageStore, connect
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.stages.sources import download_feeds


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    sources = load_sources().sources
    conn = connect(Path(env.data_dir) / "kinfolk.db")
    store = PageStore(conn)
    
    fetcher = Fetcher(env.user_agent)

    download_feeds(sources, fetcher, store)


if __name__ == "__main__":
    main()
