from types import SimpleNamespace

from kinfolk.contracts.checks import Check, Problem
from kinfolk.contracts.drafts import Draft
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.loop import write_checked_draft

LEAD = Lead(id="a1", verdict="yes", company="Ziina", reason="r", source="Wamda", title="t", link="l")
REPLY = '{"sentences": [{"text": "Ziina has 90,000 customers.", "sources": ["news"]}]}'


class CountingLlm(Llm):
    def __init__(self):
        super().__init__()
        self.prompts: list[str] = []

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        self.prompts.append(messages[0]["content"])
        return SimpleNamespace(content=REPLY, tool_calls=[])


def always_fails(draft: Draft) -> Check:
    return Check(lead_id="a1", problems=[Problem(sentence=draft.text, reason="no customer count")])


def test_a_draft_that_keeps_failing_is_rewritten_once_with_the_problems_then_returned_flagged():
    llm = CountingLlm()

    draft, check = write_checked_draft(llm, "any/model", LEAD, "me", "style", always_fails)

    assert len(llm.prompts) == 2
    assert "no customer count" in llm.prompts[1]
    assert not check.passed and draft.text == "Ziina has 90,000 customers."


def test_a_draft_that_passes_is_not_rewritten():
    llm = CountingLlm()

    write_checked_draft(llm, "any/model", LEAD, "me", "style", lambda d: Check(lead_id="a1", problems=[]))

    assert len(llm.prompts) == 1
