import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed

from kinfolk.lib.db import get_researched_leads, save_draft
from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.loop import write_checked_draft

log = logging.getLogger(__name__)

WORKERS = 5


def draft_leads(
    llm: Llm,
    writer_model: str,
    checker_model: str,
    conn: sqlite3.Connection,
    about_me: str,
    style: str,
) -> None:
    """Writes and checks a draft for every researched lead that has facts, and saves it as
    drafted or flagged. A lead with no facts is left as researched: there is nothing true to
    open the message with."""
    leads = [lead for lead in get_researched_leads(conn) if lead.facts]

    log.info("Drafting %d researched leads", len(leads))

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(
                write_checked_draft, llm, writer_model, checker_model, lead, about_me, style
            ): lead
            for lead in leads
        }

        for future in as_completed(futures):
            lead = futures[future]

            try:
                draft, result = future.result()
            except Exception:
                log.exception("Drafting %s failed and will be retried next run", lead.company)
                continue

            save_draft(conn, draft, result)
            log.info(
                "%s: %s",
                lead.company,
                "drafted" if result.passed else f"flagged ({len(result.problems)} problems)",
            )
