import json
import logging

from kinfolk.contracts.checks import Check, Problem
from kinfolk.contracts.drafts import Draft
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check.prompt import SYSTEM_PROMPT

log = logging.getLogger(__name__)


def check_draft(llm: Llm, model: str, lead: Lead, draft: Draft, about_me: str) -> Check:
    """Tests each sentence of a draft against the sources it cites. A fact is shown as its
    exact quote, the only part code has proven, so a fact whose claim overreaches cannot pass."""
    sources = {f"F{i}": f'"{fact.quote}"' for i, fact in enumerate(lead.facts, 1)}
    sources |= {"news": lead.news, "me": about_me}

    items = "\n\n".join(
        f"{n}. {sentence.text}\n"
        + ("\n".join(f"   [{s}] {sources.get(s, '(no such source)')}" for s in sentence.sources) or "   (no sources)")
        for n, sentence in enumerate(draft.sentences, 1)
    )
    reply = llm.ask(model, SYSTEM_PROMPT, [{"role": "user", "content": items}]).content or ""
    start, end = reply.find("{"), reply.rfind("}") + 1

    try:
        unsupported = json.loads(reply[start:end])["unsupported"]
        problems = [
            Problem(sentence=draft.sentences[item["sentence"] - 1].text, reason=item["reason"])
            for item in unsupported
        ]
    except (json.JSONDecodeError, KeyError, TypeError, IndexError):
        # Never let a draft pass because the check could not be read.
        log.warning("Unreadable check for %s: %s", lead.company, reply)
        problems = [Problem(sentence=draft.text, reason="the check's reply could not be read")]

    return Check(lead_id=lead.id, problems=problems)
