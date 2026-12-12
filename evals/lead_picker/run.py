import json
import logging
from pathlib import Path

from kinfolk.config.env import env

from kinfolk.lib.llm import Llm

from kinfolk.stages.picker import judge

from evals.lead_picker.score import score

CASES_PATH = Path(__file__).parent / "cases.json"


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")

    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    llm = Llm(env.llm_api_key)

    expected: list[str] = []
    actual: list[str] = []

    for case in cases:
        want = case["expected"]["verdict"]
        result = judge(
            llm,
            env.picker_model,
            source=case["input"]["source"],
            title=case["input"]["title"],
            summary=case["input"]["summary"],
        )

        expected.append(want)
        actual.append(result.verdict)

        mark = "ok  " if result.verdict == want else "MISS"
        print(f"{mark} expected {want:5} got {result.verdict:5} {case['input']['title'][:60]}")

        if result.verdict != want:
            print(f"     reason: {result.reason}")

    scored = score(expected, actual)

    print()
    print(f"model: {env.picker_model}")
    print(
        f"correct {scored.correct} of {scored.total} | "
        f"missed leads {scored.missed_leads} | false alarms {scored.false_alarms}"
    )


if __name__ == "__main__":
    main()
