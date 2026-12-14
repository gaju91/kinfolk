import logging
import sqlite3

from kinfolk.lib.db import get_drafted_leads, mark_reported
from kinfolk.lib.telegram import Telegram

from kinfolk.stages.report.card import card

log = logging.getLogger(__name__)


def send_report(telegram: Telegram, chat_id: str, conn: sqlite3.Connection) -> None:
    """Sends one summary message, then a card per drafted or flagged lead. Each lead is marked
    reported once its card is sent, so a lead is never sent twice."""
    leads = get_drafted_leads(conn)

    if not leads:
        log.info("No new drafts to report")
        return

    flagged = sum(1 for lead in leads if lead.problems)
    telegram.send(
        chat_id, f"🗞 <b>Kinfolk</b>\n🟢 {len(leads) - flagged} ready to send  ·  🟠 {flagged} to fix"
    )

    for lead in leads:
        telegram.send(chat_id, card(lead))
        mark_reported(conn, lead.id)

    log.info("Sent %d cards to Telegram", len(leads))
