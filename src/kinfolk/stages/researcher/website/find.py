import logging
import re

from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm

log = logging.getLogger(__name__)

ASK_SYSTEM_PROMPT = (
    "Reply with only the official website URL of the company, or NONE if you do not know it. "
    "No other text."
)

# Domain endings to try for a country, before the common ones.
COUNTRY_ENDINGS = {"UAE": "ae", "Saudi Arabia": "sa"}
COMMON_ENDINGS = ["com", "co", "io", "ai"]

# Words on a company's own page that show it is in this country.
COUNTRY_WORDS = {
    "UAE": ["uae", "united arab emirates", "dubai", "abu dhabi"],
    "Saudi Arabia": ["saudi", "riyadh", "jeddah", "ksa"],
}


def find_website(
    llm: Llm, model: str, fetcher: Fetcher, company: str, country: str | None
) -> str | None:
    candidates = _from_model(llm, model, company, country) + _from_name(company, country)

    for url in candidates:
        if _is_company_site(fetcher, url, company, country):
            return url

    log.info("No website found for %s", company)

    return None


def _from_model(llm: Llm, model: str, company: str, country: str | None) -> list[str]:
    where = f", a startup based in {country}" if country else ""
    reply = llm.ask(model, ASK_SYSTEM_PROMPT, f"{company}{where}.").strip()

    return [reply] if reply.startswith("http") else []


def _from_name(company: str, country: str | None) -> list[str]:
    name = re.sub(r"[^a-z0-9]", "", company.lower())
    endings = [e for e in [COUNTRY_ENDINGS.get(country or "")] if e] + COMMON_ENDINGS

    return [f"https://{name}.{ending}" for ending in endings]


def _is_company_site(fetcher: Fetcher, url: str, company: str, country: str | None) -> bool:
    page = fetcher.fetch(url)

    if page.status != 200:
        return False

    text = page.body.lower()

    if company.lower() not in text:
        return False

    # A different company can share the name, so the page must also name the country.
    # For a country we have no words for, the name alone has to do.
    words = COUNTRY_WORDS.get(country or "")

    return words is None or any(word in text for word in words)
