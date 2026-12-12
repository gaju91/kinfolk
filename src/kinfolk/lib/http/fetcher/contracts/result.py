from dataclasses import dataclass


@dataclass(frozen=True)
class FetchResult:
    url: str
    status: int
    body: str
    blocked: bool = False
