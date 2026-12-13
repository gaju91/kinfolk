from pathlib import Path
from types import SimpleNamespace

from kinfolk.contracts.items import Item

from kinfolk.lib.db import connect, save_items
from kinfolk.lib.llm import Llm

from kinfolk.stages.picker.pick import pick_leads


class RecordingLlm(Llm):
    def __init__(self):
        super().__init__()
        self.prompts: list[str] = []

    def ask(self, model, system, messages, tools=None, max_tokens=2000):
        prompt = messages[0]["content"]
        self.prompts.append(prompt)

        if "BAD" in prompt:
            raise RuntimeError("the provider is down")

        if "SILQ" in prompt:
            return self._reply('{"verdict": "yes", "company": "SILQ", "country": "Saudi Arabia", "reason": "raised"}')

        return self._reply('{"verdict": "no", "reason": "not funding news"}')

    def _reply(self, text: str):
        return SimpleNamespace(content=text, tool_calls=[])


def test_judged_items_are_not_judged_again_on_the_next_run(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_items(
        conn,
        [
            Item(title="SILQ secures $43 million", link="https://example.com/silq", source="Wamda"),
            Item(title="Threads gets a new feature", link="https://example.com/threads", source="TechCrunch"),
        ],
    )
    llm = RecordingLlm()

    pick_leads(llm, "any/model", conn)
    pick_leads(llm, "any/model", conn)

    assert len(llm.prompts) == 2
    assert conn.execute("SELECT company FROM leads").fetchall() == [("SILQ",)]
    assert conn.execute("SELECT status, COUNT(*) FROM items GROUP BY status ORDER BY status").fetchall() == [
        ("picked", 1),
        ("skipped", 1),
    ]


def test_a_failed_call_leaves_its_item_new_and_does_not_stop_the_others(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_items(
        conn,
        [
            Item(title="SILQ secures $43 million", link="https://example.com/silq", source="Wamda"),
            Item(title="BAD item", link="https://example.com/bad", source="Wamda"),
        ],
    )

    pick_leads(RecordingLlm(), "any/model", conn)

    assert conn.execute("SELECT title, status FROM items ORDER BY title").fetchall() == [
        ("BAD item", "new"),
        ("SILQ secures $43 million", "picked"),
    ]
