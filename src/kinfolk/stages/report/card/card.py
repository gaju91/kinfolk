from kinfolk.contracts.leads import Lead

# Telegram's limit for one message.
MAX_CHARS = 4096


def card(lead: Lead) -> str:
    """One lead as a plain-text message: the draft to send, what each sentence rests on, who to
    send it to, and what the check rejected if it is flagged."""
    if lead.draft is None:
        raise ValueError(f"{lead.company} has no draft")

    where = f" ({lead.country})" if lead.country else ""
    state = "FLAGGED: fix the lines below before sending" if lead.problems else "Ready to send"
    parts = [
        f"{lead.company}{where}\n{state}",
        f"Why: {lead.reason}\nNews: {lead.link}\nSite: {lead.website or '-'}",
        f"Message:\n{lead.draft.text}",
    ]

    if lead.problems:
        parts.append(
            "Problems:\n" + "\n".join(f'- "{p.sentence}": {p.reason}' for p in lead.problems)
        )

    parts.append("Sources:\n" + "\n".join(_source_lines(lead)))
    parts.append(
        "Contacts:\n"
        + ("\n".join(f"- {c.kind}: {c.value} ({c.url})" for c in lead.contacts) or "- none found")
    )

    text = "\n\n".join(parts)

    return text if len(text) <= MAX_CHARS else text[: MAX_CHARS - 1] + "…"


def _source_lines(lead: Lead) -> list[str]:
    assert lead.draft is not None
    lines = []

    for sentence in lead.draft.sentences:
        for source in sentence.sources:
            if source.startswith("F"):
                fact = lead.facts[int(source[1:]) - 1]
                lines.append(f'- {source}: "{fact.quote}" ({fact.url})')
            elif source == "news":
                lines.append("- news: the funding news above")
            elif source == "me":
                lines.append("- me: your profile")

    return list(dict.fromkeys(lines)) or ["- none"]
