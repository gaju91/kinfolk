from pathlib import Path

from kinfolk.contracts.checks import Check
from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.leads import Lead
from kinfolk.contracts.research import Research

from kinfolk.lib.db import connect, save_draft, save_leads, save_research
from kinfolk.lib.telegram import Telegram

from kinfolk.stages.report.report import send_report


class FakeTelegram(Telegram):
    def __init__(self):
        self.sent: list[str] = []

    def send(self, chat_id: str, text: str) -> None:
        self.sent.append(text)


def test_each_drafted_lead_is_sent_once_after_a_summary(tmp_path: Path):
    conn = connect(tmp_path / "test.db")
    save_leads(conn, [Lead(id="a1", verdict="yes", company="Ziina", reason="r", source="Wamda", title="t", link="l")])
    save_research(conn, Research(lead_id="a1", website="https://ziina.com", stopped_because="finished"))
    draft = Draft(lead_id="a1", sentences=[Sentence(text="Would a short call be useful?")])
    save_draft(conn, draft, Check(lead_id="a1", problems=[]))
    telegram = FakeTelegram()

    send_report(telegram, "chat", conn)
    send_report(telegram, "chat", conn)

    assert "1 ready to send" in telegram.sent[0]
    assert len(telegram.sent) == 2 and "<b>Ziina</b>" in telegram.sent[1]
