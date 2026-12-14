import logging
from concurrent.futures import ThreadPoolExecutor

from kinfolk.contracts.checks import Check
from kinfolk.contracts.drafts import Draft
from kinfolk.contracts.leads import Lead

from kinfolk.config.env import env

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check import check_draft
from kinfolk.stages.writer.message import write_draft

from evals.fixtures import load_leads, read_sender, read_style
from evals.writer.score import broken_rules

WORKERS = 4


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")

    leads = list(load_leads().values())
    sender, style = read_sender(), read_style()
    llm = Llm(env.llm_api_key)

    def draft(lead: Lead) -> list[tuple[Draft, Check]]:
        """The same steps as the writer loop, keeping each attempt so the first try can be scored."""
        first = write_draft(llm, env.writer_model, lead, sender, style)
        attempts = [(first, check_draft(llm, env.checker_model, lead, first, sender))]

        if not attempts[0][1].passed:
            second = write_draft(llm, env.writer_model, lead, sender, style, attempts[0][1].problems)
            attempts.append((second, check_draft(llm, env.checker_model, lead, second, sender)))

        return attempts

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(draft, leads))

    first_passed = final_passed = rules_kept = 0

    for lead, attempts in zip(leads, results, strict=True):
        final, check = attempts[-1]
        broken = broken_rules(final)
        first_passed += attempts[0][1].passed
        final_passed += check.passed
        rules_kept += not broken

        print(f"===== {lead.company}: {'passed' if check.passed else 'FLAGGED'} after {len(attempts)} draft(s)")
        print(final.text)

        for problem in check.problems:
            print(f"   problem: {problem.reason}")

        for rule in broken:
            print(f"   broken rule: {rule}")

        print()

    total = len(leads)
    print(f"models: writer {env.writer_model}, checker {env.checker_model}")
    print(
        f"passed the check on the first try {first_passed} of {total} | "
        f"after the rewrite {final_passed} of {total} | kept every rule {rules_kept} of {total}"
    )


if __name__ == "__main__":
    main()
