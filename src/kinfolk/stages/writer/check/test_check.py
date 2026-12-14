from types import SimpleNamespace

from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check.check import check_draft


class FakeLlm(Llm):
    def __init__(self, reply: str):
        super().__init__()
        self.reply = reply
        self.seen = ""

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        self.seen = messages[0]["content"]
        return SimpleNamespace(content=self.reply, tool_calls=[])


LEAD = Lead(
    id="a1",
    verdict="yes",
    company="Ziina",
    reason="raised",
    source="Wamda",
    title="t",
    link="l",
    facts=[Fact(claim="Ziina is the largest bank in the UAE.", quote="Licensed by the Central Bank", url="u")],
)
DRAFT = Draft(lead_id="a1", sentences=[Sentence(text="Ziina is licensed by the Central Bank.", sources=["F1"])])


def test_a_fact_is_shown_to_the_checker_as_its_quote_not_its_claim():
    llm = FakeLlm('{"unsupported": []}')

    check_draft(llm, "any/model", LEAD, DRAFT, "about me")

    assert "Licensed by the Central Bank" in llm.seen
    assert "largest bank" not in llm.seen


def test_a_draft_does_not_pass_when_the_check_cannot_be_read():
    check = check_draft(FakeLlm("Looks fine to me"), "any/model", LEAD, DRAFT, "about me")

    assert not check.passed
