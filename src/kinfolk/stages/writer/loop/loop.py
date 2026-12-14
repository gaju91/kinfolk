from kinfolk.contracts.checks import Check
from kinfolk.contracts.drafts import Draft
from kinfolk.contracts.leads import Lead

from kinfolk.lib.llm import Llm

from kinfolk.stages.writer.check import check_draft
from kinfolk.stages.writer.message import write_draft

REWRITES = 1


def write_checked_draft(
    llm: Llm,
    writer_model: str,
    checker_model: str,
    lead: Lead,
    about_me: str,
    style: str,
) -> tuple[Draft, Check]:
    """Writes a draft and checks it. A failed draft is rewritten once with the check's problems.
    If it still fails, it is returned with those problems, so a person sees why."""
    draft = write_draft(llm, writer_model, lead, about_me, style)
    result = check_draft(llm, checker_model, lead, draft, about_me)

    for _ in range(REWRITES):
        if result.passed:
            break

        draft = write_draft(llm, writer_model, lead, about_me, style, result.problems)
        result = check_draft(llm, checker_model, lead, draft, about_me)

    return draft, result
