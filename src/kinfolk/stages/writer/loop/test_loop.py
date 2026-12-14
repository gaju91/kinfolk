from types import SimpleNamespace

from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check.prompt import SYSTEM_PROMPT as CHECK_PROMPT
from kinfolk.stages.writer.loop.loop import write_checked_draft

LEAD = Lead(id="a1", verdict="yes", company="Ziina", reason="r", source="Wamda", title="t", link="l")
DRAFT = '{"sentences": [{"text": "Ziina has 90,000 customers.", "sources": ["news"]}]}'
FAILS = '{"unsupported": [{"sentence": 1, "reason": "no customer count"}]}'
PASSES = '{"unsupported": []}'


class FakeLlm(Llm):
    """Answers the writer with a fixed draft and the checker with a fixed verdict."""

    def __init__(self, verdict: str):
        super().__init__()
        self.verdict = verdict
        self.writer_prompts: list[str] = []

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        if system == CHECK_PROMPT:
            return SimpleNamespace(content=self.verdict, tool_calls=[])

        self.writer_prompts.append(messages[0]["content"])
        return SimpleNamespace(content=DRAFT, tool_calls=[])


def test_a_draft_that_keeps_failing_is_rewritten_once_with_the_problems_then_returned_flagged():
    llm = FakeLlm(FAILS)

    draft, check = write_checked_draft(llm, "writer", "checker", LEAD, "me", "style")

    assert len(llm.writer_prompts) == 2
    assert "no customer count" in llm.writer_prompts[1]
    assert not check.passed and draft.text == "Ziina has 90,000 customers."


def test_a_draft_that_passes_is_not_rewritten():
    llm = FakeLlm(PASSES)

    write_checked_draft(llm, "writer", "checker", LEAD, "me", "style")

    assert len(llm.writer_prompts) == 1
