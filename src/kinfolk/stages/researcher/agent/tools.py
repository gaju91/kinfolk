import re
from typing import Any

from pydantic import ValidationError

from kinfolk.contracts.facts import Fact
from kinfolk.contracts.research import Contact

from kinfolk.lib.html import contact_links, is_same_site, page_text, same_site_links, squash
from kinfolk.lib.http.fetcher import Fetcher

MAX_TEXT_CHARS = 8000

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_page",
            "description": "Read one page of the company's own website. Returns its text, its links, and any email, phone, WhatsApp, LinkedIn or X links on it.",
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
            "name": "add_contacts",
            "description": "Record contact details published on a page you have read. The value must appear on that page.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The page the contacts come from."},
                    "contacts": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "kind": {
                                    "type": "string",
                                    "enum": ["email", "phone", "whatsapp", "linkedin", "x", "contact_form", "other"],
                                },
                                "value": {"type": "string", "description": "Copied exactly from the page."},
                                "owner": {"type": "string", "enum": ["company", "person"]},
                                "person": {"type": "string", "description": "The person's name, when owner is person."},
                            },
                            "required": ["kind", "value", "owner"],
                        },
                    },
                },
                "required": ["url", "contacts"],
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
        self.contacts: list[Contact] = []
        self._page_texts: dict[str, str] = {}
        self._page_html: dict[str, str] = {}

    def run(self, name: str, args: dict[str, Any]) -> str:
        if name == "fetch_page":
            return self.fetch_page(args.get("url", ""))

        if name == "add_facts":
            return self.add_facts(args.get("url", ""), args.get("facts", []))

        if name == "add_contacts":
            return self.add_contacts(args.get("url", ""), args.get("contacts", []))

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
        self._page_html[url] = page.body
        links = "\n".join(f"- {link}" for link in same_site_links(page.body, url)[:40])

        contacts = "\n".join(f"- {link}" for link in contact_links(page.body))

        return f"Text:\n{text[:MAX_TEXT_CHARS]}\n\nLinks:\n{links}\n\nContact links:\n{contacts}"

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

    def add_contacts(self, url: str, contacts: list[dict[str, str]]) -> str:
        html = self._page_html.get(url)

        if html is None:
            return "Rejected: you have not read that page. Use fetch_page first."

        rejected = []

        for item in contacts:
            value = item.get("value", "").strip()

            try:
                contact = Contact.model_validate({**item, "url": url, "value": value})
            except ValidationError:
                rejected.append(value)
                continue

            if not _appears_whole(value, html):
                rejected.append(value)
            elif not any(c.kind == contact.kind and c.value == value for c in self.contacts):
                self.contacts.append(contact)

        saved = len(contacts) - len(rejected)
        note = f" Rejected, not valid or not found on the page: {rejected}" if rejected else ""

        return f"Saved {saved} contacts.{note}"


def _appears_whole(value: str, html: str) -> bool:
    """True if the value is in the page as a whole, not just the start or end of a longer one."""
    return bool(value) and re.search(rf"(?<![\w@.-]){re.escape(value)}(?![\w-])", html) is not None
