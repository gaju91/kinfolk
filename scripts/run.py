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

# Stages: the pipeline steps
from kinfolk.stages.picker import pick_leads
from kinfolk.stages.researcher import research_leads
from kinfolk.stages.sources import collect_items


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("LiteLLM").setLevel(logging.WARNING)

    sources = load_sources().sources
    conn = connect(Path(env.data_dir) / "kinfolk.db")
    fetcher = Fetcher(env.user_agent)
    llm = Llm(env.llm_api_key)

    collect_items(sources, fetcher, conn)
    pick_leads(llm, env.picker_model, conn)
    research_leads(llm, env.researcher_model, fetcher, conn)


if __name__ == "__main__":
    main()
