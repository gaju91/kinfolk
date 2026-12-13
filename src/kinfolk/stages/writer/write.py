import json
import logging

from pydantic import ValidationError

from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.prompt import SYSTEM_PROMPT

log = logging.getLogger(__name__)

MIN_WORDS, MAX_WORDS = 50, 100

# The start of the news is enough to say why now; the rest would pull the draft away from the facts.
NEWS_CHARS = 600


def write_draft(llm: Llm, model: str, lead: Lead, about_me: str, style: str) -> Draft:
    """Drafts a first message to the lead's founder. Raises ValueError if the reply cannot be
    read or a sentence cites a source that does not exist."""
    
    facts = "\n".join(f"F{i}. {fact.claim} (\"{fact.quote}\")" for i, fact in enumerate(lead.facts, 1))
    prompt = (
        f"About me:\n{about_me}\n\n{style}\n\n"
        f"Company: {lead.company}\nFunding news: {lead.summary[:NEWS_CHARS]}\n\nFacts:\n{facts or 'none'}"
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
