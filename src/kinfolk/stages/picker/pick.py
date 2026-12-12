import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed

from kinfolk.contracts.leads import Lead

from kinfolk.lib.db import get_new_items, save_leads, set_item_status
from kinfolk.lib.llm import Llm

from kinfolk.stages.picker.judge import judge

log = logging.getLogger(__name__)

WORKERS = 5


def pick_leads(llm: Llm, model: str, conn: sqlite3.Connection) -> None:
    items = get_new_items(conn)
    picked = 0

    log.info("Judging %d new items", len(items))

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(judge, llm, model, item.source, item.title, item.summary): item
            for item in items
        }

        for future in as_completed(futures):
            item = futures[future]

            try:
                result = future.result()
            except Exception:
                log.exception("Judging %r failed and will be retried next run", item.title)
                continue

            if result.verdict == "no":
                set_item_status(conn, item.id, "skipped")
                continue

            lead = Lead(
                id=item.id,
                verdict=result.verdict,
                company=result.company,
                country=result.country,
                reason=result.reason,
                source=item.source,
                title=item.title,
                link=item.link,
                summary=item.summary[:600],
            )
            save_leads(conn, [lead])
            set_item_status(conn, item.id, "picked")
            picked += 1

    log.info("%d of %d picked", picked, len(items))
