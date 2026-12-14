# Standard library
import logging
from pathlib import Path

# Config: settings and the list of sources
from kinfolk.config.env import env
from kinfolk.config.sources import load_sources

# Lib: tools that know nothing about the pipeline
from kinfolk.lib.db import connect
from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm
from kinfolk.lib.telegram import Telegram

# Stages: the pipeline steps
from kinfolk.stages.picker import pick_leads
from kinfolk.stages.report import send_report
from kinfolk.stages.researcher import research_leads
from kinfolk.stages.sources import collect_items
from kinfolk.stages.writer import draft_leads


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("LiteLLM").setLevel(logging.WARNING)

    profile = Path(env.profile_dir)
    about_me, style = profile / "me.md", profile / "style.md"

    # Checked before any work, so a run never ends with research done and no way to draft.
    if not about_me.exists() or not style.exists():
        print(f"Write {about_me} and {style} first: the Writer drafts every message from them.")
        return

    sources = load_sources().sources
    conn = connect(Path(env.data_dir) / "kinfolk.db")
    fetcher = Fetcher(env.user_agent)
    llm = Llm(env.llm_api_key)

    collect_items(sources, fetcher, conn)
    pick_leads(llm, env.picker_model, conn)
    research_leads(llm, env.researcher_model, fetcher, conn)
    draft_leads(
        llm, env.writer_model, env.checker_model, conn, about_me.read_text(), style.read_text()
    )

    if env.telegram_token and env.telegram_chat_id:
        send_report(Telegram(env.telegram_token), env.telegram_chat_id, conn)
    else:
        print("Telegram is not set up, so no cards were sent. See .env.example.")


if __name__ == "__main__":
    main()
