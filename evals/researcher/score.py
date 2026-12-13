from dataclasses import dataclass
from typing import Literal

from kinfolk.contracts.facts import Fact

from kinfolk.lib.html import is_same_site

SiteOutcome = Literal["right site", "right refusal", "wrong site", "missed site"]


@dataclass
class Score:
    total: int
    right_sites: int
    right_refusals: int
    wrong_sites: int
    missed_sites: int
    must_find_hits: int
    must_find_total: int


def site_outcome(expected: str | None, found: str | None) -> SiteOutcome:
    """Compares the site the researcher found with the labelled one. None means "no site"."""
    if expected is None:
        return "right refusal" if found is None else "wrong site"

    if found is None:
        return "missed site"

    return "right site" if is_same_site(found, expected) else "wrong site"


def found_phrases(must_find: list[str], facts: list[Fact]) -> list[str]:
    """The labelled phrases that appear in at least one fact's claim or quote."""
    text = " ".join(f"{fact.claim} {fact.quote}" for fact in facts).lower()

    return [phrase for phrase in must_find if phrase.lower() in text]


def score(outcomes: list[SiteOutcome], must_find_hits: int, must_find_total: int) -> Score:
    return Score(
        total=len(outcomes),
        right_sites=outcomes.count("right site"),
        right_refusals=outcomes.count("right refusal"),
        wrong_sites=outcomes.count("wrong site"),
        missed_sites=outcomes.count("missed site"),
        must_find_hits=must_find_hits,
        must_find_total=must_find_total,
    )
