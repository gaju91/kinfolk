from dataclasses import dataclass


@dataclass
class Score:
    total: int
    correct: int
    missed_leads: int
    false_alarms: int


def score(expected: list[str], actual: list[str]) -> Score:
    pairs = list(zip(expected, actual, strict=True))

    return Score(
        total=len(pairs),
        correct=sum(1 for want, got in pairs if want == got),
        missed_leads=sum(1 for want, got in pairs if want == "yes" and got == "no"),
        false_alarms=sum(1 for want, got in pairs if want == "no" and got == "yes"),
    )
