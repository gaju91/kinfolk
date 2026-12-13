import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed

from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research

from kinfolk.lib.db import get_unresearched_leads, save_research
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.agent import research_company
from kinfolk.stages.researcher.website import find_website

log = logging.getLogger(__name__)

WORKERS = 5


def research_leads(llm: Llm, model: str, fetcher: Fetcher, conn: sqlite3.Connection) -> None:
    leads = get_unresearched_leads(conn)

    log.info("Researching %d new leads", len(leads))

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {pool.submit(_research_one, llm, model, fetcher, lead): lead for lead in leads}

        for future in as_completed(futures):
            lead = futures[future]

            try:
                research = future.result()
            except Exception:
                log.exception("Researching %s failed and will be retried next run", lead.company)
                continue

            save_research(conn, research)
            log.info(
                "%s: %d facts, %d contacts (%s)",
                lead.company,
                len(research.facts),
                len(research.contacts),
                research.stopped_because,
            )


def _research_one(llm: Llm, model: str, fetcher: Fetcher, lead: Lead) -> Research:
    website = (
        find_website(llm, model, fetcher, lead.company, lead.country, lead.summary)
        if lead.company
        else None
    )

    if website is None:
        return Research(lead_id=lead.id, stopped_because="no site found")

    return research_company(llm, model, fetcher, lead.id, lead.company or "", website)
