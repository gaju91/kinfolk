from dataclasses import dataclass


@dataclass(frozen=True)
class FetchResult:
    url: str
    status: int
    body: str
    from_cache: bool = False
    blocked: bool = False
