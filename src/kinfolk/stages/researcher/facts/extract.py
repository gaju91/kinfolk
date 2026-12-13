import json
import logging
import re
from html import unescape

from kinfolk.contracts.facts import Fact

from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.facts.prompt import SYSTEM_PROMPT

log = logging.getLogger(__name__)

MAX_PAGE_CHARS = 12000


def extract_facts(llm: Llm, model: str, url: str, html: str) -> list[Fact]:
    text = _page_text(html)[:MAX_PAGE_CHARS]
    reply = llm.ask(model, SYSTEM_PROMPT, f"Page: {url}\n\n{text}")

    start, end = reply.find("["), reply.rfind("]") + 1

    try:
        found = json.loads(reply[start:end])
    except json.JSONDecodeError:
        log.warning("Unreadable reply for %s: %s", url, reply)
        return []

    facts = []

    for item in found:
        claim, quote = str(item.get("claim", "")).strip(), _squash(str(item.get("quote", "")))

        # The model's quote must be in the page. If not, the fact is dropped.
        if claim and quote and quote in text:
            facts.append(Fact(claim=claim, quote=quote, url=url))
        else:
            log.info("Dropped a fact whose quote is not on %s: %r", url, quote)

    return facts


def _page_text(html: str) -> str:
    without_code = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", html)

    return _squash(unescape(re.sub(r"<[^>]+>", " ", without_code)))


def _squash(text: str) -> str:
    return " ".join(text.split())
