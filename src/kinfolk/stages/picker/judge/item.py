import logging

from pydantic import ValidationError

from kinfolk.lib.llm import Llm

from kinfolk.stages.picker.contracts import Verdict
from kinfolk.stages.picker.judge.prompt import SYSTEM_PROMPT

log = logging.getLogger(__name__)


def judge(llm: Llm, model: str, source: str, title: str, summary: str) -> Verdict:
    prompt = f"Source: {source}\nTitle: {title}\nSummary: {summary[:600]}"
    reply = llm.ask(model, SYSTEM_PROMPT, [{"role": "user", "content": prompt}]).content or ""

    start, end = reply.find("{"), reply.rfind("}") + 1

    try:
        return Verdict.model_validate_json(reply[start:end])
    except ValidationError:
        log.warning("Unreadable reply for %r: %s", title, reply)

        return Verdict(verdict="maybe", reason="the model's reply could not be read")
