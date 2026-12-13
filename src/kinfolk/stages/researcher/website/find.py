import logging
import re

from kinfolk.lib.html import page_text
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.website.prompt import SAME_COMPANY_PROMPT, SYSTEM_PROMPT

log = logging.getLogger(__name__)

# Domain endings to try for a country, before the common ones.
COUNTRY_ENDINGS = {"UAE": "ae", "Saudi Arabia": "sa"}
COMMON_ENDINGS = ["com", "co", "io", "ai"]
PAGE_CHARS = 3000


def find_website(
    llm: Llm, model: str, fetcher: Fetcher, company: str, country: str | None, summary: str
) -> str | None:
    candidates = _from_model(llm, model, company, country) + _from_name(company, country)

    for url in _with_www(candidates):
        if _is_company_site(llm, model, fetcher, url, company, summary):
            return url

    log.info("No website found for %s", company)

    return None


def _from_model(llm: Llm, model: str, company: str, country: str | None) -> list[str]:
    where = f", a startup based in {country}" if country else ""
    prompt = f"{company}{where}."
    reply = (
        llm.ask(model, SYSTEM_PROMPT, [{"role": "user", "content": prompt}]).content or ""
    ).strip()

    return [reply] if reply.startswith("http") else []


def _from_name(company: str, country: str | None) -> list[str]:
    name = re.sub(r"[^a-z0-9]", "", company.lower())
    endings = [e for e in [COUNTRY_ENDINGS.get(country or "")] if e] + COMMON_ENDINGS

    return [f"https://{name}.{ending}" for ending in endings]


def _with_www(urls: list[str]) -> list[str]:
    """Some sites only answer on www., so each address is followed by its www. form."""
    result = []

    for url in urls:
        www = url.replace("://", "://www.", 1)

        for candidate in [url] if "://www." in url else [url, www]:
            if candidate not in result:
                result.append(candidate)

    return result


def _is_company_site(
    llm: Llm, model: str, fetcher: Fetcher, url: str, company: str, summary: str
) -> bool:
    page = fetcher.fetch(url)

    if page.status != 200:
        return False

    text = page_text(page.body)

    if company.lower() not in text.lower():
        return False

    # A different company can share the name, so the model compares the page with the news.
    prompt = f"News summary: {summary}\n\nWebsite homepage text: {text[:PAGE_CHARS]}"
    reply = llm.ask(model, SAME_COMPANY_PROMPT, [{"role": "user", "content": prompt}]).content or ""

    return reply.strip().upper().startswith("YES")
