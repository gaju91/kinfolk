from kinfolk.lib.llm import Llm

from kinfolk.stages.picker.judge.item import judge


class FakeLlm(Llm):
    def __init__(self, reply: str):
        super().__init__()
        self.reply = reply

    def ask(self, model: str, system: str, prompt: str, max_tokens: int = 2000) -> str:
        return self.reply


def test_an_unreadable_reply_becomes_maybe_and_does_not_crash():
    result = judge(FakeLlm("Sorry, I cannot help"), "any/model", "Wamda", "Acme raises $4M", "text")

    assert result.verdict == "maybe"
