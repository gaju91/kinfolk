import json
import logging

from pydantic import ValidationError

from kinfolk.contracts.checks import Problem
from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.message.prompt import SYSTEM_PROMPT

log = logging.getLogger(__name__)

MIN_WORDS, MAX_WORDS = 50, 100


def write_draft(
    llm: Llm,
    model: str,
    lead: Lead,
    about_me: str,
    style: str,
    problems: list[Problem] | None = None,
) -> Draft:
    """Drafts a first message to the lead's founder. With `problems` from a check, it writes the
    message again without them. Raises ValueError if the reply cannot be read or a sentence cites
    a source that does not exist."""
    facts = "\n".join(
        f'F{i}. "{fact.quote}" (summary: {fact.claim})' for i, fact in enumerate(lead.facts, 1)
    )
    prompt = (
        f"About me:\n{about_me}\n\n{style}\n\n"
        f"Company: {lead.company}\nFunding news: {lead.news}\n\nFacts:\n{facts or 'none'}"
    )

    if problems:
        rejected = "\n".join(f'- "{p.sentence}" because {p.reason}' for p in problems)
        prompt += (
            f"\n\nA checker rejected these sentences of your last draft:\n{rejected}\n"
            "Write the message again. Reword each of them so the sources support it, or leave it out."
        )
    reply = llm.ask(model, SYSTEM_PROMPT, [{"role": "user", "content": prompt}]).content or ""
    start, end = reply.find("{"), reply.rfind("}") + 1

    try:
        sentences = [Sentence.model_validate(s) for s in json.loads(reply[start:end])["sentences"]]
    except (json.JSONDecodeError, KeyError, TypeError, ValidationError) as error:
        raise ValueError(f"Unreadable draft for {lead.company}: {reply}") from error

    allowed = {"news", "me"} | {f"F{i}" for i in range(1, len(lead.facts) + 1)}
    unknown = {source for s in sentences for source in s.sources} - allowed

    if unknown:
        raise ValueError(f"Draft for {lead.company} cites sources that do not exist: {unknown}")

    draft = Draft(lead_id=lead.id, sentences=sentences)
    words = len(draft.text.split())

    if not MIN_WORDS <= words <= MAX_WORDS:
        log.warning("Draft for %s has %d words", lead.company, words)

    return draft
