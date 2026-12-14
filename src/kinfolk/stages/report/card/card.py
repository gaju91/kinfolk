from html import escape
from urllib.parse import urlparse

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.leads import Lead

# How each kind of contact link is named on the card.
LINK_NAMES = {
    "linkedin": "LinkedIn",
    "x": "X",
    "whatsapp": "WhatsApp",
    "contact_form": "Form",
    "other": "Link",
}


def card(lead: Lead) -> str:
    """One lead as a short Telegram message in HTML: the company, a few labelled rows, and the
    message to send (tap it to copy)."""
    if lead.draft is None:
        raise ValueError(f"{lead.company} has no draft")

    rows = []

    if lead.country:
        rows.append(("Where", _text(lead.country)))

    # The headline is the link text, so it is clear the link opens that article.
    rows.append(("News", f'<a href="{_attr(lead.link)}">{_text(_shorten(lead.title))}</a>'))

    if lead.website:
        rows.append(("Site", f'<a href="{_attr(lead.website)}">{_text(_host(lead.website))}</a>'))

    reach = [_contact(c) for c in lead.contacts if _reachable(c)]
    rows.append(("Reach", " · ".join(reach) or "<i>none published</i>"))
    rows.extend(("Fix", f"<i>{_text(p.reason)}</i>") for p in lead.problems)

    status = "🟠" if lead.problems else "🟢"
    # Labels go in fixed-width code cells, padded to one width, so the values line up as a column.
    table = "\n".join(f"<code>{label:<5} │</code> {value}" for label, value in rows)

    return f"{status} <b>{_text(lead.company or '')}</b>\n\n{table}\n\n<pre>{_text(lead.draft.text)}</pre>"


def _reachable(contact: Contact) -> bool:
    # A link, an email or a number can take a message. A street address cannot.
    return contact.value.startswith("http") or contact.kind in ("email", "phone", "whatsapp")


def _contact(contact: Contact) -> str:
    if contact.value.startswith("http"):
        # A person's link is shown by their name, so it is clear who it reaches.
        name = contact.person or LINK_NAMES.get(contact.kind, "Link")
        return f'<a href="{_attr(contact.value)}">{_text(name)}</a>'

    # Telegram makes plain emails and phone numbers tappable by itself.
    return _text(contact.value)


def _shorten(text: str, limit: int = 60) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _host(url: str) -> str:
    return urlparse(url).netloc.removeprefix("www.")


def _text(value: str) -> str:
    return escape(value, quote=False)


def _attr(value: str) -> str:
    return escape(value, quote=True)
