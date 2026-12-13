import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from kinfolk.contracts.research import Research

from kinfolk.config.env import env

from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher import find_website, research_company

from evals.researcher.score import found_phrases, score, site_outcome

CASES_PATH = Path(__file__).parent / "cases.json"
WORKERS = 5


def research(llm: Llm, fetcher: Fetcher, case: dict[str, Any]) -> tuple[Research, float]:
    """Runs the researcher on one case the same way the stage does: find the site, then read it."""
    started = time.monotonic()
    lead = case["input"]
    model = env.researcher_model

    website = find_website(llm, model, fetcher, lead["company"], lead["country"], lead["summary"])

    if website is None:
        result = Research(lead_id=case["id"], stopped_because="no site found")
    else:
        result = research_company(llm, model, fetcher, case["id"], lead["company"], website)

    return result, time.monotonic() - started


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")

    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    llm = Llm(env.llm_api_key)
    fetcher = Fetcher(env.user_agent)

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(lambda case: research(llm, fetcher, case), cases))

    outcomes = []
    hits = total = 0

    for case, (result, seconds) in zip(cases, results, strict=True):
        expected = case["expected"]
        outcome = site_outcome(expected["website"], result.website)
        found = (
            found_phrases(expected["must_find"], result.facts) if outcome == "right site" else []
        )
        outcomes.append(outcome)
        hits += len(found)
        total += len(expected["must_find"])

        mark = "ok  " if outcome in ("right site", "right refusal") else "MISS"
        print(
            f"{mark} {case['input']['company']:13} {outcome:13} {result.website or '-':28} "
            f"{len(result.facts):2} facts {len(result.contacts):2} contacts "
            f"found {len(found)}/{len(expected['must_find'])}  {seconds:4.0f}s  ({result.stopped_because})"
        )

        for phrase in expected["must_find"]:
            if phrase not in found:
                print(f"     not found: {phrase}")

    scored = score(outcomes, hits, total)

    print()
    print(f"model: {env.researcher_model}")
    print(
        f"sites: right {scored.right_sites}, right refusals {scored.right_refusals}, "
        f"wrong {scored.wrong_sites}, missed {scored.missed_sites} (of {scored.total}) | "
        f"must-find facts: {scored.must_find_hits} of {scored.must_find_total}"
    )


if __name__ == "__main__":
    main()
