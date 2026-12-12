from typing import Literal

from pydantic import BaseModel


class Verdict(BaseModel):
    verdict: Literal["yes", "maybe", "no"]
    company: str | None = None
    country: str | None = None
    reason: str = ""
