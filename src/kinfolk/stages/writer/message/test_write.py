from types import SimpleNamespace

import pytest

from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.message.write import write_draft


class FakeLlm(Llm):
    def __init__(self, reply: str):
        super().__init__()
        self.reply = reply

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        return SimpleNamespace(content=self.reply, tool_calls=[])


LEAD = Lead(
    id="a1",
    verdict="yes",
    company="Ziina",
    reason="raised",
    source="Wamda",
    title="t",
    link="l",
    facts=[Fact(claim="Ziina is licensed.", quote="Licensed by the Central Bank", url="https://ziina.com")],
)


def test_a_sentence_citing_a_fact_the_lead_does_not_have_is_rejected():
    reply = '{"sentences": [{"text": "You serve 40,000 merchants.", "sources": ["F7"]}]}'

    with pytest.raises(ValueError, match="F7"):
        write_draft(FakeLlm(reply), "any/model", LEAD, "about me", "style")
