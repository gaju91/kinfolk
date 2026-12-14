from dataclasses import dataclass


@dataclass
class Score:
    bad_total: int
    caught: int
    good_total: int
    false_alarms: int


def score(expected: list[str], passed: list[bool]) -> Score:
    """`expected` is "pass" or "fail" per sentence; `passed` is whether the Checker passed it."""
    pairs = list(zip(expected, passed, strict=True))

    return Score(
        bad_total=sum(1 for want, _ in pairs if want == "fail"),
        caught=sum(1 for want, got in pairs if want == "fail" and not got),
        good_total=sum(1 for want, _ in pairs if want == "pass"),
        false_alarms=sum(1 for want, got in pairs if want == "pass" and not got),
    )
