from html import escape
from urllib.parse import urlparse

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.leads import Lead

# Telegram's limit for one message.
MAX_CHARS = 4096

CONTACT_ICONS = {
    "email": "✉️",
    "phone": "📞",
    "whatsapp": "💬",
    "linkedin": "💼",
    "x": "𝕏",
    "contact_form": "📝",
    "other": "🔗",
}


def card(lead: Lead) -> str:
    """One lead as a Telegram message in HTML: who it is, the message (tap it to copy), what to fix
    if it is flagged, who to send it to, and the quote behind each sentence, folded away."""
    if lead.draft is None:
        raise ValueError(f"{lead.company} has no draft")

    header = f"{'🟠' if lead.problems else '🟢'} <b>{_text(lead.company or '')}</b>"

    if lead.country:
        header += f"  ·  {_text(lead.country)}"

    parts = [
        f"{header}\n<i>{_text(lead.reason)}</i>",
        f"✍️ <b>Message</b>  <i>tap to copy</i>\n<pre>{_text(lead.draft.text)}</pre>",
    ]

    if lead.problems:
        fixes = "\n".join(f"• “{_text(p.sentence)}”\n   {_text(p.reason)}" for p in lead.problems)
        parts.append(f"⚠️ <b>Fix before sending</b>\n{fixes}")

    contacts = "\n".join(_contact_line(c) for c in lead.contacts) or "<i>none published</i>"
    parts.append(f"📇 <b>Send to</b>\n{contacts}")

    links = [f'<a href="{_attr(lead.link)}">News</a>']

    if lead.website:
        links.append(f'<a href="{_attr(lead.website)}">{_text(_host(lead.website))}</a>')

    footer = "🔗 " + "  ·  ".join(links)
    sources = _sources(lead)
    full = "\n\n".join([*parts, sources, footer])

    # The sources are the part to drop if a message is too long for Telegram.
    return full if len(full) <= MAX_CHARS else "\n\n".join([*parts, footer])


def _sources(lead: Lead) -> str:
    assert lead.draft is not None
    lines = []

    for sentence in lead.draft.sentences:
        for source in sentence.sources:
            if source.startswith("F"):
                fact = lead.facts[int(source[1:]) - 1]
                lines.append(
                    f'{source}  “{_text(fact.quote)}”  <a href="{_attr(fact.url)}">{_text(_host(fact.url))}</a>'
                )
            elif source == "news":
                lines.append("news  the funding news")
            elif source == "me":
                lines.append("me  your profile")

    body = "\n".join(dict.fromkeys(lines)) or "none"

    return f"📎 <b>Sources</b>\n<blockquote expandable>{body}</blockquote>"


def _contact_line(contact: Contact) -> str:
    icon = CONTACT_ICONS[contact.kind]
    who = f"  <i>{_text(contact.person)}</i>" if contact.person else ""

    if contact.value.startswith("http"):
        label = _host(contact.value) + urlparse(contact.value).path.rstrip("/")
        return f'{icon} <a href="{_attr(contact.value)}">{_text(label)}</a>{who}'

    # Telegram makes plain emails and phone numbers tappable by itself.
    return f"{icon} {_text(contact.value)}{who}"


def _host(url: str) -> str:
    return urlparse(url).netloc.removeprefix("www.")


def _text(value: str) -> str:
    return escape(value, quote=False)


def _attr(value: str) -> str:
    return escape(value, quote=True)
