from typing import Any

from kinfolk.contracts.facts import Fact

from kinfolk.lib.html import is_same_site, page_text, same_site_links, squash
from kinfolk.lib.http.fetcher import Fetcher

MAX_TEXT_CHARS = 8000

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_page",
            "description": "Read one page of the company's own website. Returns its text and its links.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "A page address from the links you were shown."}
                },
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_facts",
            "description": "Record facts from a page you have read. Each needs an exact quote from that page.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The page the facts come from."},
                    "facts": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"claim": {"type": "string"}, "quote": {"type": "string"}},
                            "required": ["claim", "quote"],
                        },
                    },
                },
                "required": ["url", "facts"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finish",
            "description": "Call this when you have read the useful pages.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


class ResearchTools:
    def __init__(self, fetcher: Fetcher, website: str):
        self.fetcher = fetcher
        self.website = website
        self.pages_read: list[str] = []
        self.facts: list[Fact] = []
        self._page_texts: dict[str, str] = {}

    def run(self, name: str, args: dict[str, Any]) -> str:
        if name == "fetch_page":
            return self.fetch_page(args.get("url", ""))

        if name == "add_facts":
            return self.add_facts(args.get("url", ""), args.get("facts", []))

        return f"Unknown tool: {name}"

    def fetch_page(self, url: str) -> str:
        if not is_same_site(url, self.website):
            return "Not allowed: that page is outside the company's website."

        page = self.fetcher.fetch(url)

        if page.blocked:
            return "Not allowed: the site's robots.txt blocks this page."

        if page.status != 200:
            return f"Could not read the page (status {page.status})."

        text = page_text(page.body)
        self.pages_read.append(url)
        self._page_texts[url] = text
        links = "\n".join(f"- {link}" for link in same_site_links(page.body, url)[:40])

        return f"Text:\n{text[:MAX_TEXT_CHARS]}\n\nLinks:\n{links}"

    def add_facts(self, url: str, facts: list[dict[str, str]]) -> str:
        text = self._page_texts.get(url)

        if text is None:
            return "Rejected: you have not read that page. Use fetch_page first."

        rejected = []

        for item in facts:
            claim, quote = item.get("claim", "").strip(), squash(item.get("quote", ""))

            if claim and quote and quote in text:
                self.facts.append(Fact(claim=claim, quote=quote, url=url))
            else:
                rejected.append(quote)

        saved = len(facts) - len(rejected)
        note = f" Rejected, quote not found on the page: {rejected}" if rejected else ""

        return f"Saved {saved} facts.{note}"
