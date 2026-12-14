import json
import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from kinfolk.contracts.checks import Check
from kinfolk.contracts.drafts import Draft, Sentence

from kinfolk.config.env import env

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check import check_draft

from evals.checker.score import score
from evals.fixtures import load_leads, read_sender

CASES_PATH = Path(__file__).parent / "cases.json"
WORKERS = 5


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")

    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    leads = load_leads()
    sender = read_sender()
    llm = Llm(env.llm_api_key)

    def check(case: dict[str, Any]) -> Check:
        lead = leads[case["company"]]
        draft = Draft(lead_id=lead.id, sentences=[Sentence(**case["sentence"])])

        return check_draft(llm, env.checker_model, lead, draft, sender)

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(check, cases))

    for case, result in zip(cases, results, strict=True):
        got = "pass" if result.passed else "fail"
        mark = "ok  " if got == case["expected"] else "MISS"
        print(f"{mark} expected {case['expected']:4} got {got:4} {case['kind']:38} {case['sentence']['text'][:60]}")

        if got != case["expected"] and result.problems:
            print(f"     reason: {result.problems[0].reason}")

    scored = score([case["expected"] for case in cases], [result.passed for result in results])

    print()
    print(f"model: {env.checker_model}")
    print(
        f"caught {scored.caught} of {scored.bad_total} bad sentences | "
        f"false alarms {scored.false_alarms} of {scored.good_total} good sentences"
    )


if __name__ == "__main__":
    main()
