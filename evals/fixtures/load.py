import json
from pathlib import Path

from kinfolk.contracts.leads import Lead

HERE = Path(__file__).parent


def load_leads() -> dict[str, Lead]:
    """Frozen researched leads: real quotes copied from each company's site, so the evals do not
    depend on live websites. Keyed by company name."""
    rows = json.loads((HERE / "leads.json").read_text(encoding="utf-8"))

    return {
        row["company"]: Lead(verdict="yes", reason="", source="Wamda", title="", link="", **row)
        for row in rows
    }


def read_sender() -> str:
    return (HERE / "sender.md").read_text(encoding="utf-8")


def read_style() -> str:
    return (HERE / "style.md").read_text(encoding="utf-8")
